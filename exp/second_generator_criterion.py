#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eq. (9) hit-rate check on the relative-score generator.

Same protocol as the original held-out cell check, on the second generator:
  - fit c_R, F_R from verification-only scan timings R(n),
  - fit c_B, F_B from scrambled candidate-gather timings B(k),
  - freeze kappa = c_R/c_B, dp = (F_B-F_R)/c_B on the fit instance,
  - score the cross-product (n,k) cells of three held-out instances.

No parameters are fitted on the held-out instances.  Rows carry a float32
normalized score; the predicate is 0.40 < score <= 0.80 with an 18% override
mask, i.e. the relative-score generator's candidate predicate, not a cap.

  python second_generator_criterion.py
"""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

NEW, OLD = 0.40, 0.80
OVERRIDE_P = 0.18
N_ROWS = 1 << 20
POOL = 32768
REPS = 25

FIT_NS = [512, 1024, 2048, 4096, 8192, 16384, 32768, 65536]
FIT_KS = [8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
HOLD_NS = [64, 128, 256, 394, 512, 1024, 2048, 4096, 16384, 65536]
HOLD_KS = [64, 128, 182, 256, 512, 1024, 2048, 4096, 6144, 12288, 24576, 30720]

INSTANCES = [
    dict(tag="fit", seed=20261228),
    dict(tag="H1 replicate", seed=101),
    dict(tag="H2 small pool", seed=202, pool=16384),
    dict(tag="H3 wide band", seed=303, new=0.35, old=0.75),
]


class Inst:
    def __init__(self, N, seed, pool=POOL, new=NEW, old=OLD):
        rng = np.random.default_rng(seed)
        self.v = rng.random(N, dtype=np.float32)
        # override mask keyed to entity-day groups of 58 rows
        ng = N // 58 + 1
        groups = rng.random(ng) < OVERRIDE_P
        self.ov = groups[np.arange(N, dtype=np.int32) // 58]
        self.cand = np.flatnonzero((self.v > new) & (self.v <= old))
        pick = rng.choice(self.cand, size=min(pool, len(self.cand)),
                          replace=False)
        self.cand = pick.astype(np.int32)
        self.new, self.old = float(new), float(old)
        self.loff = N // 2
        self.N = N

    def R(self, n):
        v = self.v[self.loff:self.loff + n]
        ov = self.ov[self.loff:self.loff + n]
        return int(np.count_nonzero((v > self.new) & (v <= self.old) & ~ov))

    def B(self, k):
        c = self.cand[:k]
        v = self.v[c]
        ov = self.ov[c]
        return int(np.count_nonzero((v > self.new) & (v <= self.old) & ~ov))


def timed_block(fns, reps):
    out = {k: [] for k in fns}
    for _ in range(2):
        for f in fns.values():
            f()
    for _ in range(reps):
        for k, f in fns.items():
            t0 = time.perf_counter()
            f()
            out[k].append((time.perf_counter() - t0) * 1e6)
    return {k: float(np.median(v)) for k, v in out.items()}


def fit_instance(inst):
    tr = timed_block({str(n): (lambda nn=n: inst.R(nn)) for n in FIT_NS},
                     REPS)
    tb = timed_block({str(k): (lambda kk=k: inst.B(kk)) for k in FIT_KS},
                     REPS)
    ns = np.array(FIT_NS, float)
    ks = np.array(FIT_KS, float)
    rv = np.array([tr[str(n)] for n in FIT_NS])
    bv = np.array([tb[str(k)] for k in FIT_KS])
    cR, FR = np.polyfit(ns, rv, 1)
    cB, FB = np.polyfit(ks, bv, 1)
    kappa = float(cR / cB)
    dp = float((FB - FR) / cB)
    return dict(tR=tr, tB=tb,
                coef=dict(c_R_us_per_row=float(cR), c_B_us_per_cand=float(cB),
                          F_R_us=float(FR), F_B_us=float(FB),
                          kappa=kappa, dp=dp,
                          n0=float(dp / kappa) if kappa else None,
                          r2R=float(1 - np.sum((rv - (FR + cR * ns)) ** 2) /
                                   max(np.sum((rv - rv.mean()) ** 2), 1e-18)),
                          r2B=float(1 - np.sum((bv - (FB + cB * ks)) ** 2) /
                                   max(np.sum((bv - bv.mean()) ** 2), 1e-18))))


def main():
    rows = []
    fit = None
    details = []
    for ii, cfg in enumerate(INSTANCES):
        inst = Inst(N_ROWS, seed=cfg["seed"], pool=cfg.get("pool", POOL),
                    new=cfg.get("new", NEW), old=cfg.get("old", OLD))
        if ii == 0:
            fit = fit_instance(inst)
        tr = timed_block({str(n): (lambda nn=n: inst.R(nn)) for n in HOLD_NS},
                         REPS)
        tb = timed_block({str(k): (lambda kk=k: inst.B(kk))
                          for k in HOLD_KS if k <= len(inst.cand)}, REPS)
        details.append(dict(tag=cfg["tag"], seed=cfg["seed"],
                            tR=tr, tB=tb, eR=fit["coef"]))
    coef = fit["coef"]
    kappa, dp = coef["kappa"], coef["dp"]
    for ii, (cfg, det) in enumerate(zip(INSTANCES[1:], details[1:])):
        for n in HOLD_NS:
            r = det["tR"][str(n)]
            for k in HOLD_KS:
                if str(k) not in det["tB"]:
                    continue
                b = det["tB"][str(k)]
                meas = b < r
                crit = (k + dp) < kappa * n
                cut = (k / n) < 0.25
                rows.append(dict(inst=cfg["tag"], n=n, k=k, r=float(r),
                                 b=float(b), measured_B=bool(meas),
                                 criterion_B=bool(crit), cutoff_B=bool(cut),
                                 criterion_ok=bool(crit == meas),
                                 cutoff_ok=bool(cut == meas)))

    cells = len(rows)
    crit_ok = sum(x["criterion_ok"] for x in rows)
    cut_ok = sum(x["cutoff_ok"] for x in rows)
    band_meas = sum(x["measured_B"] for x in rows)
    band_crit = sum(x["criterion_B"] for x in rows)
    # cost of a wrong route as a fraction of summed recompute
    def regret(key):
        bad = 0.0
        denom = sum(x["r"] for x in rows)
        for x in rows:
            if not x[key]:
                bad += abs(x["b"] - x["r"])
        return 100.0 * bad / denom
    b = c = 0
    for x in rows:
        if x["criterion_ok"] and not x["cutoff_ok"]:
            b += 1
        if x["cutoff_ok"] and not x["criterion_ok"]:
            c += 1
    out = dict(generator="relative-score-v1", n_rows=N_ROWS, pool=POOL,
               reps=REPS, fit=dict(coef=coef, tR=fit["tR"], tB=fit["tB"]),
               instances=details,
               summary=dict(cells=cells,
                            criterion_right=int(crit_ok),
                            criterion_pct=round(100.0 * crit_ok / cells, 2),
                            cutoff_right=int(cut_ok),
                            cutoff_pct=round(100.0 * cut_ok / cells, 2),
                            band_measured=int(band_meas),
                            band_criterion=int(band_crit),
                            b=int(b), c=int(c), discordant=int(b + c),
                            criterion_regret_pct=round(regret("criterion_ok"), 2),
                            cutoff_regret_pct=round(regret("cutoff_ok"), 2)),
               cells=rows)
    path = os.path.join(OUT, "second_generator_criterion.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(dict(coef=coef, summary=out["summary"]), indent=1))
    print("wrote", path)


if __name__ == "__main__":
    main()