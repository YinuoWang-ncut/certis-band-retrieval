#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P2-1: an independent external scope set + a heavy-density probe.

Three Medicaid SDUD NDCs never used for any fitting or for the 25-scope table
(candidates 31722054510, 64980026501, 55111025860), five-stage protocol, 40 reps.
Each NDC gives four scopes: zero (empty band), sparse (q90), dense (q60) and
a heavy cell (q40) that lands in the region k/n in [0.25, 0.50], where the
frozen tuple predicts R and the cutoff 0.25 predicts B.  Output:
exp/out/e1_sdud_fresh.json
"""
import io, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import certis as C
import masked_pipeline as M
import e2e_breakeven as E
import e1_sdud as S

FRESH = [("31722054510", 1679488, 24992, 144),
         ("64980026501", 1099514, 50034, 139),
         ("55111025860", 3371382, 100134, 231)]
DENSQ = [("sparse", 0.90), ("dense", 0.60), ("heavy", 0.40)]
SHAPES = ["empty", "masked", "flip", "mixed"]


def build_plans(codes, rows):
    plans = []
    for ci, (code, u, r, nr) in enumerate(codes):
        vals = S.expand(rows[code])
        n = int(len(vals))
        Ovals = {tag: max(2, int(np.quantile(vals, q))) for tag, q in DENSQ}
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


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "e1_sdud_fresh.json")
    codes = FRESH
    rows = S.read_rows({c[0] for c in codes})
    plans = build_plans(codes, rows)
    print("plans", len(plans), flush=True)
    t0 = time.time()
    store, sigma0 = S.build_store(plans)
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
        tot = E.run_block(jobs, reps, rng)
        n = int(store.scope_len(code))
        rR, rB, rPF = float(np.median(tot["R"])), float(np.median(tot["B"])), float(np.median(tot["PF"]))
        lo, hi = S.boot_ci(tot["R"], tot["B"])
        lo_pf, hi_pf = S.boot_ci(tot["R"], tot["PF"])
        crit = bool(k + E.DP < E.KAPPA * n)
        rec = dict(tag=p["tag"], scope=p["scope"], dens=p["dens"], shape=p["shape"],
                   code=codes[p["code_i"]][0], n=n, k=k, flips=flips, ratio_med=rB / rR,
                   ratio_ci=[lo, hi], ratio_pf_med=rPF / rR, ratio_pf_ci=[lo_pf, hi_pf],
                   pf_path=("B" if crit else "R"), crit_band=crit, check_ok=bool(chk.get("ok")),
                   t={kk: [float(x) for x in v] for kk, v in tot.items()},
                   cap=[N, O], aux=A)
        out.append(rec)
        print("%-24s n %7d k %7d fl %6d B/R %.3f [%.3f,%.3f] PF/R %.3f %s" %
              (p["tag"], n, k, flips, rB / rR, lo, hi, rPF / rR, "band" if crit else "scan"), flush=True)
    res = dict(source="CMS Medicaid State Drug Utilization Data 2024 (independent NDC set)", reps=reps,
               codes=[dict(ndc=c[0], units=c[1], rx=c[2], rows=c[3]) for c in codes],
               densq=DENSQ, cells=out)
    with io.open(out_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("wrote", out_path)


if __name__ == "__main__":
    main()