#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""E1: second real workload from CMS Medicaid State Drug Utilization Data 2024.

Each SDUD row is a (state, NDC, quarter) aggregate: units U and prescriptions R.
We expand U units over R prescription lines (units differ by at most one), giving
a real (code, units) row store.  Four high-volume NDCs give four scope sizes n;
per NDC we run an empty cell and sparse/dense x {masked, flip, mixed} cells on
the same five-stage protocol as Table 9 (probe, verify, mask, emit, write-back).
Caps are set from published per-line unit quantiles: old cap O, new O-1.
The 2 GB CSV is streamed straight from CMS (no local copy).
Output: exp/out/e1_sdud.json
"""
import argparse, collections, csv, io, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import certis as C
import masked_pipeline as M
import e2e_breakeven as E

CSV_URL = "https://download.medicaid.gov/data/sdud2024_updatedJuly2026.csv"
OUT = os.path.join(HERE, "out", "e1_sdud.json")
TARGETS = [25000, 50000, 100000, 200000]
SHAPES = ["empty", "masked", "flip", "mixed"]
DENSQ = [("sparse", 0.90), ("dense", 0.60)]


CSV_LOCAL = os.environ.get("SDUD_CSV") or r"E:\certis_data\sdud2024.csv"
def stream_rows():
    if os.path.exists(CSV_LOCAL) and os.path.getsize(CSV_LOCAL) > 0:
        # archived prefix: parse complete lines only (last line may be truncated)
        f = io.open(CSV_LOCAL, encoding="utf-8-sig", errors="replace", newline="")
        rd = csv.DictReader(f)
        for row in rd:
            if None in row or None in row.values():
                continue
            yield row
        return
    p = subprocess.Popen(["curl.exe", "-L", "-sS", CSV_URL], stdout=subprocess.PIPE, text=True,
                         encoding="utf-8-sig", errors="replace")
    rd = csv.DictReader(p.stdout)
    for row in rd:
        yield row
    p.stdout.close(); p.wait()


def _num(x):
    try:
        return int(float((x or "0").replace(",", "")))
    except Exception:
        return 0


def pick_codes():
    agg = collections.defaultdict(lambda: [0, 0, 0])
    for row in stream_rows():
        u = _num(row.get("Units Reimbursed")); r = _num(row.get("Number of Prescriptions"))
        if r <= 0 or u <= 0:
            continue
        a = agg[row["NDC"].strip()]
        a[0] += u; a[1] += r; a[2] += 1
    cands = [(k, v[0], v[1], v[2]) for k, v in agg.items() if v[2] >= 8 and v[0] / v[1] >= 1.5]
    chosen = []
    for tgt in TARGETS:
        used = {x[0] for x in chosen}
        left = [c for c in cands if c[0] not in used]
        if not left:
            break
        chosen.append(min(left, key=lambda x: abs(x[2] - tgt)))
    return chosen


def read_rows(codes):
    rows = collections.defaultdict(list)
    for row in stream_rows():
        c = row["NDC"].strip()
        if c not in codes:
            continue
        u = _num(row.get("Units Reimbursed")); r = _num(row.get("Number of Prescriptions"))
        if r > 0 and u > 0:
            rows[c].append((u, r))
    return rows


def expand(rows):
    vals = []
    for u, r in rows:
        b, rem = divmod(u, r)
        b = max(1, b)
        vals.append(np.full(r, b, dtype=np.int16))
        if rem:
            vals.append(np.full(rem, b + 1, dtype=np.int16))
    return np.concatenate(vals)


def build_plans(codes, rows):
    plans = []
    for ci, (code, u, r, nr) in enumerate(codes):
        vals = expand(rows[code])
        n = int(len(vals))
        Ovals = {tag: max(2, int(np.quantile(vals, q))) for tag, q in DENSQ}
        if Ovals['sparse'] == Ovals['dense']:
            continue  # degenerate: both quantiles select one band value
        for shape in SHAPES:
            if shape == "empty":
                O = int(vals.max()) + 1
                plans.append(dict(scope="n%d" % ci, dens="zero", shape=shape, tag="n%d/empty" % ci,
                                  code_i=ci, O=O, N=O - 1, A=O - 1, n=n, vals=vals, ov=False))
            else:
                for tag, _ in DENSQ:
                    O = Ovals[tag]
                    A = O - 1 if shape == "masked" else O
                    plans.append(dict(scope="n%d" % ci, dens=tag, shape=shape,
                                      tag="n%d/%s/%s" % (ci, shape, tag),
                                      code_i=ci, O=O, N=O - 1, A=A, n=n, vals=vals,
                                      ov=(shape == "mixed")))
    return plans


def build_store(plans, seed=7):
    rng = np.random.default_rng(seed)
    n_c = [int(p["n"]) for p in plans]
    total = int(sum(n_c))
    code_of = np.repeat(np.arange(len(plans), dtype=np.int32), n_c)
    unit = np.concatenate([p["vals"] for p in plans]).astype(np.int16)
    n_g = total // M.DAYS_PER_GROUP + 1
    gid = (np.arange(total, dtype=np.int32) // M.DAYS_PER_GROUP).astype(np.int32)
    c_line = np.argsort(code_of, kind="stable").astype(np.int32)
    c_ptr = np.zeros(len(plans) + 1, dtype=np.int64); np.cumsum(n_c, out=c_ptr[1:])
    inst = dict(unit=unit, amt=rng.uniform(10, 500, total).astype(np.float32),
                gid=gid, code=code_of, c_ptr=c_ptr, c_line=c_line, n_l=total, n_g=int(n_g))
    ovg = np.zeros(n_g, dtype=bool)
    row0 = 0
    for p in plans:
        n = p["n"]; g0 = gid[row0]; g1 = gid[row0 + n - 1] + 1
        if p["ov"]:
            ovg[g0:g1] = rng.random(g1 - g0) < M.OVERRIDE_P
        row0 += n
    sigma = np.zeros(total, dtype=np.int8)
    row0 = 0
    for p in plans:
        n = p["n"]; sl = slice(row0, row0 + n); row0 += n
        ov = ovg[gid[sl]]
        sg = (unit[sl] > p["O"]).astype(np.int8) + (unit[sl] > p["A"]).astype(np.int8)
        sigma[sl] = np.where(ov, np.int8(-1), sg).astype(np.int8)
    store = C.Store(inst, ovg, build_index=True)
    return store, sigma


def boot_ci(a, b, B=2000, seed=11):
    a = np.asarray(a, float); b = np.asarray(b, float)
    r = b / a
    rng = np.random.default_rng(seed)
    bs = [float(np.median(r[rng.integers(0, len(r), len(r))])) for _ in range(B)]
    return float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    codes = pick_codes()
    print("codes", [(c[0], c[2]) for c in codes], flush=True)
    rows = read_rows({c[0] for c in codes})
    plans = build_plans(codes, rows)
    t0 = time.time()
    store, sigma0 = build_store(plans)
    print("store", store.n_l, "build %.1fs" % (time.time() - t0), flush=True)
    sigma = sigma0.copy()
    ov8 = np.zeros(store.n_l, dtype=bool).view(np.uint8)
    n_max = max(p["n"] for p in plans) + 8
    buf = M.Buf(n_max, n_max)
    out = []
    for ci, p in enumerate(plans):
        O, N, A = p["O"], p["N"], p["A"]
        E.CO, E.CN, E.AUX, E.S_STAR = O, N, A, 0
        M.CAP_OLD, M.CAP_NEW, M.AUX_CAP, M.S_STAR = O, N, A, 0
        code = ci
        rng = np.random.default_rng(101 + ci)
        chk, cand = E.check_cell(store, sigma0, sigma, ov8, buf, code)
        print(p["tag"], "check", chk.get("ok"), chk.get("arms", {}).get("R", {}).get("flips"), flush=True)
        if not chk.get("ok"):
            raise SystemExit("check failed %s %r" % (p["tag"], chk))
        k = int(len(cand))
        flips = int(chk["arms"]["R"]["flips"])
        sb = sigma0[cand]; flip_pos = cand[sb == 0].astype(np.int32); sig_band = sb.copy()
        def reset(cand=cand, sig_band=sig_band, flip_pos=flip_pos):
            if cand.size: sigma[cand] = sig_band
            if flip_pos.size: ov8[flip_pos] = 0
        how_R = M.build_rule(int(store.scope_len(code)))
        how_B = M.build_rule(k)
        jobs = {"R": (lambda c=code, h=how_R: E.arm_R(store, sigma, c, ov8, buf, 1, h), reset),
                "B": (lambda c=code, h=how_B: E.arm_B(store, sigma, c, ov8, buf, 1, h), reset),
                "PF": (lambda c=code, hR=how_R, hB=how_B: E.routed(store, sigma, c, ov8, buf, 1, False, hR, hB), reset)}
        tot = E.run_block(jobs, a.reps, rng)
        n = int(store.scope_len(code))
        rR, rB, rPF = float(np.median(tot["R"])), float(np.median(tot["B"])), float(np.median(tot["PF"]))
        lo, hi = boot_ci(tot["R"], tot["B"])
        lo_pf, hi_pf = boot_ci(tot["R"], tot["PF"])
        crit = bool(k + E.DP < E.KAPPA * n)
        rec = dict(tag=p["tag"], scope=p["scope"], dens=p["dens"], shape=p["shape"],
                   code=codes[p["code_i"]][0], n=n, k=k, flips=flips, ratio_med=rB / rR,
                   ratio_ci=[lo, hi], ratio_pf_med=rPF / rR, ratio_pf_ci=[lo_pf, hi_pf],
                   pf_path=("B" if crit else "R"), crit_band=crit, check_ok=bool(chk.get("ok")),
                   t={kk: [float(x) for x in v] for kk, v in tot.items()},
                   cap=[N, O], aux=A)
        out.append(rec)
        print("%-22s n %7d k %7d fl %6d B/R %.3f [%.3f,%.3f] PF/R %.3f [%.3f,%.3f] %s" %
              (p["tag"], n, k, flips, rB / rR, lo, hi, rPF / rR, lo_pf, hi_pf, "band" if crit else "scan"), flush=True)
    res = dict(source="CMS Medicaid State Drug Utilization Data 2024", reps=a.reps,
               codes=[dict(ndc=c[0], units=c[1], rx=c[2], rows=c[3]) for c in codes],
               cells=out)
    with io.open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("wrote", a.out)


if __name__ == "__main__":
    main()