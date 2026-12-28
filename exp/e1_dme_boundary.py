#!/usr/bin/env python
"""E1: second-programme boundary evidence on DME Supplier Services claims.

Three public DME scopes (the same 4 -> 6 MUE cap move, 2024 Q2 -> 2024 Q3):
A6534 (441 claims), A6533 (2,097), A6530 (10,262).  Per-supplier published
Tot_Suplr_Srvcs / Tot_Suplr_Clms are expanded to claim lines by placing S
services on K claims as evenly as possible (units differ by at most one).

The store uses the paper's masked-pipeline construction: one moved cap
(4 -> 6) plus a standing stricter cap (5), so unit-5 candidates flip and
unit-6 candidates are masked; overrides are assigned at the supplier group.
Both arms charge probe (for B), verify/mask, emit and support write-back in
one clock.  Three processes x 60 repetitions; output:
exp/out/e1_dme_boundary.json
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import certis as C
import masked_pipeline as M

CODES = [("A6534", 441), ("A6533", 2097), ("A6530", 10262)]
OLD_CAP, NEW_CAP, AUX_CAP = 4, 6, 5
S_STAR = 1
DELTA = -1
OVERRIDE_P = 0.18
SEED = 424242
DME = os.environ.get("CERTIS_DME") or r"E:\certis_data\dme"

# masked_pipeline's scan/gather reads these module globals at call time.
M.CAP_OLD, M.CAP_NEW, M.AUX_CAP = OLD_CAP, NEW_CAP, AUX_CAP
M.S_STAR = S_STAR


def _num(x):
    try:
        return int(float(str(x).replace(",", "").strip()))
    except (TypeError, ValueError):
        return 0


def load_claims():
    """code -> list of (npi, claims, services); aggregate rental rows."""
    cache = os.path.join(DME, "api_cache")
    out = {}
    for code, _n in CODES:
        fp = os.path.join(cache, code + ".json")
        rows = json.load(open(fp, encoding="utf-8-sig"))
        agg = collections.defaultdict(lambda: [0, 0])
        for row in rows:
            npi = str(row.get("Suplr_NPI", "")).strip()
            s = _num(row.get("Tot_Suplr_Srvcs", ""))
            k = _num(row.get("Tot_Suplr_Clms", ""))
            if s > 0 and k > 0:
                agg[npi][0] += s
                agg[npi][1] += k
        out[code] = [(npi, v[1], v[0]) for npi, v in sorted(agg.items())]
    return out


def build(data):
    """One store: claims expanded evenly within each supplier group."""
    rng = np.random.default_rng(SEED)
    gid_parts, unit_parts, code_parts = [], [], []
    gid = 0
    override = []
    for ci, (code, n_expect) in enumerate(CODES):
        n_code = 0
        for _npi, k, s in data[code]:
            q, rem = divmod(s, k)
            u = np.full(k, q, dtype=np.int16)
            if rem:
                u[:rem] = q + 1
            unit_parts.append(u)
            gid_parts.append(np.full(k, gid, dtype=np.int32))
            override.append(bool(rng.random() < OVERRIDE_P))
            n_code += k
            gid += 1
        assert n_code == n_expect, (code, n_code, n_expect)
        code_parts.append(np.full(n_code, ci, dtype=np.int32))

    unit = np.concatenate(unit_parts)
    gid_arr = np.concatenate(gid_parts)
    code_of = np.concatenate(code_parts)
    total = len(unit)
    perm = rng.permutation(total)
    unit = unit[perm]
    gid_arr = gid_arr[perm]
    code_of = code_of[perm]
    override = np.asarray(override, dtype=bool)
    n_c = [int((code_of == ci).sum()) for ci in range(len(CODES))]
    c_line = np.argsort(code_of, kind="stable").astype(np.int32)
    c_ptr = np.zeros(len(CODES) + 1, dtype=np.int64)
    np.cumsum(n_c, out=c_ptr[1:])
    inst = dict(unit=unit,
                amt=rng.uniform(10, 500, total).astype(np.float32),
                gid=gid_arr, code=code_of, c_ptr=c_ptr, c_line=c_line,
                n_l=total, n_g=gid)
    store = C.Store(inst, override, build_index=True)
    ov = override[store.gid]
    sigma = ((store.unit > OLD_CAP) & ~ov).astype(np.int8)
    sigma += (store.unit > AUX_CAP).astype(np.int8)
    sigma = np.where(ov, np.int8(-1), sigma).astype(np.int8)
    return store, sigma


def maintain(sigma, pos, sv, delta):
    if pos.size == 0:
        return
    m = sv >= 0
    sigma[pos[m]] = (sv[m] + np.int8(delta)).astype(np.int8)


def mask_into_sv(sigma, src, cnt, buf, out):
    if not cnt:
        return 0, None
    sv = sigma[src[:cnt]]
    mk = buf.b1[:cnt]
    np.equal(sv, S_STAR, out=mk)
    keep = int(np.count_nonzero(mk))
    return M._compact(mk, src[:cnt], keep, out, "fast"), sv


def verify_emit_R(store, sigma, code, ov8, buf):
    kscan = M.scan_into(store, code, buf, "fast")
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def verify_emit_B(store, sigma, cand, ov8, buf):
    kscan = M.gather_into(store, cand, buf, "fast", "fast")
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def arm_R(store, sigma, code, ov8, buf):
    fresh, kscan, cnt, sv = verify_emit_R(store, sigma, code, ov8, buf)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, DELTA)
    return fresh, kscan, cnt


def arm_B(store, sigma, code, ov8, buf):
    cand = store.band_u(code, OLD_CAP, NEW_CAP)
    fresh, kscan, cnt, sv = verify_emit_B(store, sigma, cand, ov8, buf)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, DELTA)
    return fresh, kscan, cnt


def ground_truth(store, code):
    lo, hi = store.cptr[code], store.cptr[code + 1]
    lid = store.cline[lo:hi]
    v = store.unit[lid]
    ov = store.override[store.gid[lid]]
    old = ((v > OLD_CAP) & ~ov) | (v > AUX_CAP)
    new = ((v > NEW_CAP) & ~ov) | (v > AUX_CAP)
    return np.sort(lid[old != new]).astype(np.int32)


def check(store, sigma0):
    out = []
    max_n = max(int(store.scope_len(ci)) for ci in range(len(CODES)))
    max_k = max(len(store.band_u(ci, OLD_CAP, NEW_CAP)) for ci in range(len(CODES)))
    buf = M.Buf(max_n, max_k + 2)
    for ci, (code, _n) in enumerate(CODES):
        cand = store.band_u(ci, OLD_CAP, NEW_CAP)
        sb = sigma0[cand]
        flip_pos = cand[sb == S_STAR].astype(np.int32)
        exp = np.sort(flip_pos)
        gt = ground_truth(store, ci)
        exp_sig = sigma0.copy()
        nv = cand[sb >= 0]
        exp_sig[nv] = (sigma0[nv] + np.int8(DELTA)).astype(np.int8)
        rec = dict(code=code, n=int(store.scope_len(ci)), k=int(len(cand)),
                   flips=int(len(flip_pos)), gt_eq_expect=bool(np.array_equal(exp, gt)))
        for arm in ("R", "B"):
            sigma = sigma0.copy()
            ov8 = np.zeros(store.n_l, dtype=np.uint8)
            if arm == "R":
                fresh, ks, cn = arm_R(store, sigma, ci, ov8, buf)
            else:
                fresh, ks, cn = arm_B(store, sigma, ci, ov8, buf)
            got = np.sort(buf.o2[:cn].astype(np.int32).copy())
            rec[arm] = dict(
                set_eq=bool(np.array_equal(got, exp)),
                fresh_ok=bool(fresh == cn),
                state_ok=bool(np.array_equal(sigma, exp_sig)),
                kscan=int(ks), flips=int(cn), emitted=fresh)
        rec["ok"] = (rec["gt_eq_expect"] and
                     all(rec[a]["set_eq"] and rec[a]["fresh_ok"] and rec[a]["state_ok"]
                         for a in ("R", "B")))
        out.append(rec)
    return out, buf


def run_once(reps, seed):
    data = load_claims()
    store, sigma0 = build(data)
    checks, buf = check(store, sigma0)
    if not all(c["ok"] for c in checks):
        raise SystemExit("correctness check failed: " + json.dumps(checks, indent=1))
    rng = np.random.default_rng(seed)
    res = {}
    sigma_work = sigma0.copy()
    ov8 = np.zeros(store.n_l, dtype=np.uint8)
    for ci, (code, _n) in enumerate(CODES):
        jobs = {
            "R": lambda ci=ci: arm_R(store, sigma_work, ci, ov8, buf),
            "B": lambda ci=ci: arm_B(store, sigma_work, ci, ov8, buf),
        }
        times = {k: np.empty(reps, dtype=float) for k in jobs}
        for r in range(reps):
            order = [str(x) for x in rng.permutation(["R", "B"])]
            for name in order:
                # restore the snapshot outside the clock
                sigma_work[:] = sigma0
                ov8[:] = 0
                call = jobs[name]
                t0 = time.perf_counter()
                call()
                times[name][r] = (time.perf_counter() - t0) * 1e6
        sigma_work[:] = sigma0
        ov8[:] = 0
        res[code] = dict(n=int(store.scope_len(ci)),
                         k=int(len(store.band_u(ci, OLD_CAP, NEW_CAP))),
                         R_us=float(np.median(times["R"])),
                         B_us=float(np.median(times["B"])),
                         ratio=float(np.median(times["B"]) / np.median(times["R"])),
                         R_iqr=[float(np.percentile(times["R"], 25)),
                                float(np.percentile(times["R"], 75))],
                         B_iqr=[float(np.percentile(times["B"], 25)),
                                float(np.percentile(times["B"], 75))])
    return checks, res


def fit(rows):
    """OLS T = F + c*x for R over n and B over k; boundary tuple."""
    ns = np.array([r["n"] for r in rows], float)
    ks = np.array([r["k"] for r in rows], float)
    tr = np.array([r["R_us"] for r in rows], float)
    tb = np.array([r["B_us"] for r in rows], float)
    cR, FR = np.polyfit(ns, tr, 1)
    cB, FB = np.polyfit(ks, tb, 1)
    kappa = cR / cB
    dp = (FB - FR) / cB
    n0 = dp / kappa
    pred = []
    for r in rows:
        pred.append(dict(code=r["code"], n=r["n"], k=r["k"],
                         measured=("B" if r["B_us"] < r["R_us"] else "R"),
                         model=("B" if r["k"] + dp < kappa * r["n"] else "R"),
                         margin=float(r["k"] + dp - kappa * r["n"])))
    return dict(F_R_us=float(FR), c_R_ns_per_row=float(cR * 1e3),
                F_B_us=float(FB), c_B_ns_per_claim=float(cB * 1e3),
                kappa=float(kappa), delta_p=float(dp), n0_rows=float(n0),
                predictions=pred)


def one_process(reps, seed):
    checks, rows = run_once(reps, seed)
    rows_list = [dict(code=c, **rows[c]) for c, _ in CODES]
    return dict(checks=checks, rows=rows_list)


def aggregate(parts):
    checks = parts[0]["checks"]
    rows = []
    for c, _n in CODES:
        per = [next(r for r in p["rows"] if r["code"] == c) for p in parts]
        rows.append(dict(
            code=c, n=per[0]["n"], k=per[0]["k"],
            R_us=float(np.median([r["R_us"] for r in per])),
            B_us=float(np.median([r["B_us"] for r in per])),
            ratio=float(np.median([r["ratio"] for r in per])),
            R_range=[float(min(r["R_us"] for r in per)),
                     float(max(r["R_us"] for r in per))],
            B_range=[float(min(r["B_us"] for r in per)),
                     float(max(r["B_us"] for r in per))]))
    return checks, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=60)
    ap.add_argument("--processes", type=int, default=3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--single", action="store_true")
    ap.add_argument("--tmp-prefix", default=os.path.join(HERE, "out", "_e1_part"))
    ap.add_argument("--out", default=os.path.join(HERE, "out", "e1_dme_boundary.json"))
    args = ap.parse_args()

    if args.single or args.processes <= 1:
        parts = [one_process(args.reps, args.seed)]
    else:
        parts = []
        for p in range(args.processes):
            fp = "%s%d.json" % (args.tmp_prefix, p)
            subprocess.run([sys.executable, os.path.abspath(__file__),
                            "--single", "--reps", str(args.reps),
                            "--seed", str(1000 + p), "--out", fp],
                           check=True, stdout=subprocess.DEVNULL)
            parts.append(json.load(open(fp, encoding="utf-8")))
            os.remove(fp)
    checks, rows = aggregate(parts)
    boundary = fit(rows)
    out = dict(source=dict(
        programme="DME Supplier Services MUE",
        mue_move="4 -> 6 (2024 Q2 -> 2024 Q3)",
        scopes=[c for c, _ in CODES],
        claim_expansion="S services over K claims as evenly as possible (units differ <=1)",
        host="reference host (same build as paper timing)",
        processes=args.processes if not args.single else 1),
        checks=checks, rows=rows, boundary=boundary)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=False)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()