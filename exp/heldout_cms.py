#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Held-out workload: the frozen routing tuple on a CMS rule version it never saw.

Why this file exists
--------------------
Every routing number in the paper is fitted and scored on the same 600-correction
replay (2026 Q4 practitioner PTP topology, mue_2026q2_pra).  A referee asked
whether the tuple travels to a workload that took no part in fitting it: an
unseen rule version / code group, or a second public workload (e.g. a CMS
cross-version holdout).

This script replays the *same* protocol (`exp/veto_duel_rot.py`: 60 batches,
pi_c = 0.01, cap mix 50/50, alternating arm order, tR / tB = mean of one cold
and one warm observation) on a held-out corpus:

  rule version   2026 Q3 practitioner PTP full tables (q2026q3_ccipra_f1..f4.zip)
  MUE season     mue_2026q1_pra   (the calibration used Q4 PTP + mue_2026q2_pra)
  instance       fresh claim instance, seed INST_SEED (calibration: 20261104)
  stream         fresh stream seed STREAM_SEED (calibration: 31337)

Nothing is refitted before scoring: the tuple is read from
`certis.CALIB["order-controlled"]`, the same record `policy600.py` prints.
Scoring follows `lopo.score` / `policy600.policy`:

  agreement      pred_B = (k + dp < kappa n)  vs  stopwatch tB < tR
  extra cost     on a wrong route, the branch taken minus the branch that won
  policies       fixed scan / probe-first (Eq. 9) / veto-first (Eq. 9 + Eq. 10)

A diagnostic refit on the held-out replay is reported next to the frozen tuple
(it answers "would a deployment that fitted here have got a different line?",
not "does the paper's line pass").

Corpus files are not redistributed; `data/fetch.py` fetches them (or set
CERTIS_DATA to a tree holding raw/ and mue/).

  python exp/heldout_cms.py run --rep 0            writes exp/out/heldout_rot_0.json
  python exp/heldout_cms.py eval                   writes exp/out/heldout_cms.json
  python exp/heldout_cms.py all --procs 3
"""
import argparse
import glob
import io
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")

W12 = os.environ.get("CERTIS_PROTO") or os.path.join(HERE, "prototype", "w12")
W8 = os.path.join(os.path.dirname(W12), "w8")
sys.path.insert(0, ROOT)
sys.path.insert(0, W12)
sys.path.insert(0, W8)

import certis as C                                          # noqa: E402
import run_w12 as W                                         # noqa: E402
import w8_lib as L                                          # noqa: E402

MIX = {"cap_low": 0.5, "cap_high": 0.5, "pair": 0.0}
BATCHES = 60
PI_C = 0.01
BATCH_N = 1000

# Held-out workload (disjoint from the calibration workload in rule version,
# MUE season, claim instance and stream).
HOLD = dict(
    ptp=["q2026q3_ccipra_f1.zip", "q2026q3_ccipra_f2.zip",
         "q2026q3_ccipra_f3.zip", "q2026q3_ccipra_f4.zip"],
    season="mue_2026q1_pra",
    inst_seed=20261222,
    stream_seed=424242,
    n_g=1_000_000,
    shares=[0.10, 0.30, 0.35, 0.15, 0.10],
)
CAL = dict(ptp=L.PTP_Q4, season="mue_2026q2_pra", inst_seed=20261104,
           stream_seed=31337)


def load_topology(ptp_files, season):
    """Same construction as run_w12.load_topology, with the corpus pinned."""
    pairs, raw_rows = L.parse_ptp(files=ptp_files)
    mue = L.parse_mue(season=season)
    cid, rule_keys, topo = L.topology(pairs, mue)
    n_codes = len(cid)
    cap_of_code = np.full(n_codes, -1, dtype=np.int32)
    k = 0
    for c in mue:
        cap_of_code[cid[c]] = k
        k += 1
    deg = np.zeros(n_codes)
    for a, b in pairs:
        deg[cid[a]] += 1
        deg[cid[b]] += 1
    p_uni = np.ones(n_codes) / n_codes
    wdeg = deg + 1.0
    p_deg = wdeg / wdeg.sum()
    pair_codes = [(int(kk // L.BIG), int(kk % L.BIG)) for kk in rule_keys]
    topo = dict(cid=cid, cap_of_code=cap_of_code, rule_keys=rule_keys,
                topo=topo, raw_rows=raw_rows, p_uni=p_uni, p_deg=p_deg,
                pair_codes=pair_codes, n_codes=n_codes)
    topo["ptp_pairs"] = int(len(pairs))
    topo["mue_codes"] = int(len(mue))
    topo["n_codes_used"] = int(n_codes)
    return topo


def build(work, seed_stream):
    topo = load_topology(work["ptp"], work["season"])
    rng0 = np.random.default_rng(work["inst_seed"])
    inst = L.build_instance(work["n_g"], np.array(work["shares"]),
                            topo["p_deg"], topo["cid"], rng0)
    override = rng0.random(inst["n_g"]) < C.OVERRIDE_P
    store = C.Store(inst, override)
    freq = np.diff(store.cptr)
    cap_codes = np.argsort(-freq)[:4000].astype(np.int32)
    rules = C.RuleSet(topo["cap_of_code"], topo["pair_codes"], rel_k=1.0, glob_k=1.0)
    rng = np.random.default_rng(seed_stream)
    stream = C.Stream(store, rules, rng, cap_codes, topo["pair_codes"])
    return topo, inst, store, rules, stream


def calib_clock():
    ref = np.arange(1 << 21, dtype=np.int64)
    v = []
    for _ in range(30):
        t0 = time.perf_counter()
        np.count_nonzero(ref >= 12345)
        v.append(time.perf_counter() - t0)
    return float(np.median(v))


def replay(work, seed_stream, batches=BATCHES, pi_c=PI_C, batch_n=BATCH_N):
    """The alternating-order duel of veto_duel_rot.py on a given workload."""
    t0 = time.time()
    topo, inst, store, rules, stream = build(work, seed_stream)
    cert = C.Certifier(store, rules, policy="R-always")
    corrs = []
    for _ in range(batches):
        corrs += [c for c in stream.batch(batch_n, pi_c, MIX, "as-is")
                  if c.kind == "cap"]
    cal0 = calib_clock()
    rows = []
    for i, c in enumerate(corrs):
        lo, hi = sorted((c.old, c.new))
        n_s = store.scope_len(c.code)
        k_n = len(store.band_u(c.code, int(lo), int(hi)))
        if i % 2 == 1:                     # rot: arm order alternates
            _, _, tB1 = cert.apply(c, path="B")
            _, _, tR2 = cert.apply(c, path="R")
            _, _, tR1 = cert.apply(c, path="R")
            _, _, tB2 = cert.apply(c, path="B")
        else:
            _, _, tR1 = cert.apply(c, path="R")
            _, _, tB2 = cert.apply(c, path="B")
            _, _, tB1 = cert.apply(c, path="B")
            _, _, tR2 = cert.apply(c, path="R")
        rows.append(dict(n=n_s, k=k_n, batch=i, tR_first=tR1, tB_second=tB2,
                         tB_first=tB1, tR_second=tR2))
    res = dict(
        workload=dict(ptp=list(work["ptp"]), season=work["season"],
                      inst_seed=work["inst_seed"], stream_seed=seed_stream,
                      n_g=work["n_g"]),
        batches=batches, pi_c=pi_c, mix=MIX, order="rot",
        n_corr=len(rows), n_l=int(store.n_l),
        n_pairs=topo["ptp_pairs"], n_codes=topo["n_codes_used"],
        n_mue=topo["mue_codes"],
        raw_ptp_rows=topo["raw_rows"],
        calib0=cal0, calib1=calib_clock(), wall_seconds=time.time() - t0,
        n_scope=[int(r["n"]) for r in rows],
        n_band=[int(r["k"]) for r in rows],
        batch=[int(r["batch"]) for r in rows],
        tR=[(r["tR_first"] + r["tR_second"]) / 2 for r in rows],
        tB=[(r["tB_first"] + r["tB_second"]) / 2 for r in rows],
        tR_first=[r["tR_first"] for r in rows],
        tR_second=[r["tR_second"] for r in rows],
        tB_first=[r["tB_first"] for r in rows],
        tB_second=[r["tB_second"] for r in rows],
    )
    return res


def cmd_run(a):
    res = replay(HOLD, HOLD["stream_seed"])
    res["rep"] = a.rep
    os.makedirs(OUT, exist_ok=True)
    path = a.out or os.path.join(OUT, "heldout_rot_%d.json" % a.rep)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh)
    print("held-out replay: %d corr, n_l %d, pairs %d, codes %d, mue %d, %.1fs -> %s"
          % (res["n_corr"], res["n_l"], res["n_pairs"], res["n_codes"], res["n_mue"],
             res["wall_seconds"], path), flush=True)
    return 0


# ------------------------------------------------------------ scoring (frozen)
def frozen_tuple():
    rec = dict(C.CALIB["order-controlled"])
    return dict(record="order-controlled", kappa=float(rec["kappa"]),
                dp=float(rec["dp"]), q_rows=float(rec["q_rows"]),
                probe_us=3.0, c_b_ns=3.0e3 / float(rec["q_rows"]))


def load_record(path, prefix=""):
    # records store seconds (Certifier.apply returns seconds); score in us
    d = json.load(io.open(path, encoding="utf-8"))
    n = np.asarray(d["n_scope"], float)
    k = np.asarray(d["n_band"], float)
    tR = np.asarray(d["tR"], float) * 1e6
    tB = np.asarray(d["tB"], float) * 1e6
    return n, k, tR, tB


def score_block(runs, tup):
    """Pooled scoring of one workload's replays against a tuple."""
    kappa, dp = tup["kappa"], tup["dp"]
    probe_us, q_rows = tup["probe_us"], tup["q_rows"]
    recs = []
    for n, k, tR_us, tB_us in runs:
        pred_B = (k + dp) < kappa * n
        real_B = tB_us < tR_us
        ok = pred_B == real_B
        extra = np.where(ok, 0.0, np.where(pred_B, tB_us - tR_us, tR_us - tB_us))
        veto = kappa * n <= (dp + q_rows)
        probe9 = probe_us + np.where(pred_B, tB_us, tR_us)
        veto10 = np.where(veto, tR_us, probe9)
        recs.append(dict(
            n=int(len(n)), agree=float(ok.mean()),
            false_admit=int((pred_B & ~real_B).sum()),
            false_refuse=int((~pred_B & real_B).sum()),
            band=int(pred_B.sum()), veto=int(veto.sum()),
            probes_bought=int((~veto).sum()),
            band_inside_veto=int((pred_B & veto).sum()),
            total_fixed_us=float(tR_us.sum()),
            total_probe9_us=float(probe9.sum()),
            total_veto10_us=float(veto10.sum()),
            total_oracle_us=float(np.minimum(tR_us, tB_us).sum()),
            extra_us=extra, tR_us=tR_us, n_arr=n, k_arr=k,
            tR_med_us=float(np.median(tR_us)), tB_med_us=float(np.median(tB_us))))
    out = dict(n_runs=len(recs))
    for key in ("agree", "total_fixed_us", "total_probe9_us", "total_veto10_us",
                "total_oracle_us", "band", "veto", "probes_bought",
                "band_inside_veto", "false_admit", "false_refuse", "n"):
        vals = [r[key] for r in recs]
        out[key + "_median"] = float(np.median(vals))
        out[key + "_all"] = vals
    extra = np.concatenate([r["extra_us"] for r in recs])
    tR = np.concatenate([r["tR_us"] for r in recs])
    n_a = np.concatenate([r["n_arr"] for r in recs])
    k_a = np.concatenate([r["k_arr"] for r in recs])
    tR_med = float(np.median(tR))
    out.update(
        n_decisions=int(len(extra)),
        agree_pooled=float(1.0 - (sum(r["false_admit"] + r["false_refuse"] for r in recs) / len(extra))),
        extra_total_ms=float(extra.sum() * 1e-3),
        extra_pct_of_fixed=float(extra.sum() / tR.sum() * 100.0),
        miss_rate=float((extra > 0).mean()),
        miss_extra_p50_us=float(np.median(extra[extra > 0])) if (extra > 0).any() else 0.0,
        miss_extra_p90_us=float(np.percentile(extra[extra > 0], 90)) if (extra > 0).any() else 0.0,
        n_med=float(np.median(n_a)), n_p90=float(np.percentile(n_a, 90)),
        k_med=float(np.median(k_a)),
        band_frac_med=float(np.median(k_a / np.maximum(n_a, 1))),
        frac_n_below_floor=float((n_a < dp / kappa).mean()),
        frac_n_below_prefloor=float((n_a < (dp + q_rows) / kappa).mean()),
        frac_stopwatch_band=float((np.concatenate([tB < tR for _, _, tR, tB in runs])).mean()),
        tR_med_us=float(np.median(tR)),
    )
    return out


def refit(runs):
    n = np.concatenate([r[0] for r in runs])
    k = np.concatenate([r[1] for r in runs])
    tR = np.concatenate([r[2] for r in runs])
    tB = np.concatenate([r[3] for r in runs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])

    FR, cR = ls(n, tR)
    FB, cB = ls(k, tB)
    return dict(F_R_us=FR, c_R_ns_per_row=cR * 1e3, F_B_us=FB,
                c_B_ns_per_row=cB * 1e3, kappa=cR / cB,
                dp=(FB - FR) / cB, F_B_minus_F_R_us=FB - FR)


def cmd_eval(a):
    tup = frozen_tuple()
    calib = []
    for p in sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json"))):
        calib.append(load_record(p))
    hold_files = sorted(glob.glob(os.path.join(OUT, "heldout_rot_*.json")))
    hold = [load_record(p) for p in hold_files]
    if not hold:
        raise SystemExit("no exp/out/heldout_rot_*.json: run the held-out replay first")
    meta = json.load(io.open(hold_files[0], encoding="utf-8"))
    res = dict(
        tuple_frozen=tup,
        heldout_workload={kk: meta[kk] for kk in
                          ("workload", "batches", "pi_c", "mix", "n_corr", "n_l",
                           "n_pairs", "n_codes", "n_mue", "raw_ptp_rows")},
        heldout_files=[os.path.basename(p) for p in hold_files],
        baseline_calibration=score_block(calib, tup) if calib else None,
        heldout=score_block(hold, tup),
        refit_calibration=refit(calib) if calib else None,
        refit_heldout=refit(hold),
    )
    with io.open(os.path.join(OUT, "heldout_cms.json"), "w", encoding="utf-8",
                 newline="\n") as fh:
        json.dump(res, fh, indent=1, default=float)
        fh.write("\n")
    b = res["baseline_calibration"]
    h = res["heldout"]
    print("frozen tuple: kappa %.4f  dp %.1f  q_rows %.1f  (probe %.1f us)"
          % (tup["kappa"], tup["dp"], tup["q_rows"], tup["probe_us"]))
    for name, s in (("calibration", b), ("held-out", h)):
        if s is None:
            continue
        print("%-11s runs %d  agree %.1f%% (pooled %.1f%%)  FA %d  FR %d  band %d  veto %d"
              % (name, s["n_runs"], 100 * s["agree_median"], 100 * s["agree_pooled"],
                 s["false_admit_median"], s["false_refuse_median"],
                 s["band_median"], s["veto_median"]))
        print("            fixed %.1f us  probe-first %.3fx  veto-first %.3fx  oracle %.3fx"
              % (s["total_fixed_us_median"], s["total_probe9_us_median"] / s["total_fixed_us_median"],
                 s["total_veto10_us_median"] / s["total_fixed_us_median"],
                 s["total_oracle_us_median"] / s["total_fixed_us_median"]))
        print("            extra %.1f ms = %.2f%% of fixed; n med %.0f p90 %.0f; k/n med %.3f; "
              "stopwatch band %.1f%%"
              % (s["extra_total_ms"], s["extra_pct_of_fixed"], s["n_med"], s["n_p90"],
                 s["band_frac_med"], 100 * s["frac_stopwatch_band"]))
    print("refit calibration: kappa %.4f dp %.1f" % (res["refit_calibration"]["kappa"], res["refit_calibration"]["dp"]))
    print("refit held-out:    kappa %.4f dp %.1f" % (res["refit_heldout"]["kappa"], res["refit_heldout"]["dp"]))
    print("-> " + os.path.join(OUT, "heldout_cms.json"))
    return 0


def cmd_all(a):
    py = sys.executable
    env = dict(os.environ)
    env.setdefault("CERTIS_DATA", r"E:\certis_data")
    for k in range(a.procs):
        out = os.path.join(OUT, "heldout_rot_%d.json" % k)
        print("### held-out process %d/%d" % (k + 1, a.procs), flush=True)
        rc = subprocess.call([py, os.path.abspath(__file__), "run", "--rep", str(k),
                              "--out", out], env=env)
        if rc != 0:
            raise SystemExit("child failed rc=%d" % rc)
    return cmd_eval(a)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--rep", type=int, default=0)
    r.add_argument("--out", default=None)
    r.set_defaults(func=cmd_run)
    e = sub.add_parser("eval")
    e.set_defaults(func=cmd_eval)
    al = sub.add_parser("all")
    al.add_argument("--procs", type=int, default=3)
    al.set_defaults(func=cmd_all)
    a = ap.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())