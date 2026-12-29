#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P2-2: expand SDUD external scopes with four new NDCs from local prefix."""
import argparse, io, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_sdud as S
import e2e_breakeven as E
import masked_pipeline as M

# target-volume matched new NDCs, all from E:\certis_data\sdud2024.csv
CHOSEN = [
    ("68180015801", 1523844, 25005, 149, 35970),
    ("72603017101", 2945147, 50031, 189, 80398),
    ("68382011605", 4257310, 100110, 223, 159976),
    ("65862046890", 11864490, 199771, 237, 298889),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=40)
    ap.add_argument("--out", default=r"E:\审稿意见\P2-2_e1_sdud_expanded.json")
    a = ap.parse_args()
    codes = [(c, u, r, nr) for c, u, r, nr, _n in CHOSEN]
    rows = S.read_rows({c[0] for c in codes})
    plans = S.build_plans(codes, rows)
    print("plans", len(plans), "n_by_code", [(c[0], len(S.expand(rows[c[0]]))) for c in codes], flush=True)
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
        print("%-22s n %7d k %7d fl %6d B/R %.3f [%.3f,%.3f] PF/R %.3f [%.3f,%.3f] %s" %
              (p["tag"], n, k, flips, rB / rR, lo, hi, rPF / rR, lo_pf, hi_pf, "band" if crit else "scan"), flush=True)
    res = dict(source="CMS Medicaid State Drug Utilization Data 2024 (archived 427 MB prefix)",
               reps=a.reps, codes=[dict(ndc=c[0], units=c[1], rx=c[2], rows=c[3]) for c in codes],
               cells=out)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, io.open(a.out, "w", encoding="utf-8"), indent=1)
    print("wrote", a.out)


if __name__ == "__main__":
    main()