#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Two grids, scored separately, and what each misroute costs.

`bigscope.json` is 24 cells, each with its own store; `same_store.json` is 70
cells inside one store.  The paper's earlier sentence -- "no false admission
beyond the tie band" -- holds for the first and not for the second, so the two
are reported apart here, with the regret rather than only the sign: a wrong sign
on a cell that sits 5% from parity costs a twentieth of the recompute, and a
wrong sign on a cell that sits 60% away costs most of it.  Regret is measured as
|t_Bf - t_R| of the arm actually taken, in microseconds, and as a share of the
summed path-R time over the whole grid.

  python exp/grid_regret.py      writes exp/out/grid_regret.json
"""
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TIE = 0.20


def score(rows, pred_key, tband_key):
    out = []
    for r in rows:
        pred = bool(r[pred_key])
        tb = float(r[tband_key])
        tr = float(r["tR"])
        meas = tb < tr
        out.append(dict(n=r["n"], k=r["k"], dens=r["dens"], tR=tr, tB=tb,
                        ratio=tb / tr, pred=pred, meas=meas, agree=pred == meas,
                        extra=0.0 if pred == meas else abs(tb - tr)))
    return out


def summarise(cells):
    def pack(sub):
        if not sub:
            return dict(cells=0, agree=0, false_admit=0, false_refuse=0,
                        regret_us=0.0, regret_p50_us=0.0, regret_pct=0.0)
        fa = sum(1 for c in sub if c["pred"] and not c["meas"])
        fr = sum(1 for c in sub if c["meas"] and not c["pred"])
        ex = np.array([c["extra"] for c in sub])
        tR = np.array([c["tR"] for c in sub])
        return dict(cells=len(sub), agree=sum(1 for c in sub if c["agree"]),
                    false_admit=fa, false_refuse=fr,
                    regret_us=float(ex.sum()),
                    regret_p50_us=float(np.median(ex[ex > 0])) if (ex > 0).any() else 0.0,
                    regret_pct=float(ex.sum() / tR.sum() * 100))

    tie = [c for c in cells if abs(c["ratio"] - 1) <= TIE]
    beyond = [c for c in cells if abs(c["ratio"] - 1) > TIE]
    return dict(all=pack(cells), tie=pack(tie), beyond=pack(beyond))


def main():
    big = json.load(io.open(os.path.join(HERE, "bigscope.json"), encoding="utf-8"))
    same = json.load(io.open(os.path.join(OUT, "same_store.json"), encoding="utf-8"))

    g24 = score(big["rows"], "pred_23-proc", "tBf")
    g24b = score(big["rows"], "pred_3-arm", "tBf")
    g70 = score(same["rows"], "pred_band", "tBf")

    res = dict(tie_band=TIE,
               grid24=summarise(g24), grid24_three_arm=summarise(g24b),
               grid70=summarise(g70),
               grid24_rows=g24, grid70_rows=g70,
               note="regret = |t_Bf - t_R| on misrouted cells; t_Bf includes the probe")

    with io.open(os.path.join(OUT, "grid_regret.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)
        f.write("\n")

    for name in ("grid24", "grid24_three_arm", "grid70"):
        s = res[name]
        for part in ("all", "tie", "beyond"):
            p = s[part]
            print("%-16s %-6s cells %2d  agree %2d  fa %2d  fr %2d  regret %7.1f us "
                  "(p50 %6.1f, %.1f%% of summed tR)"
                  % (name, part, p["cells"], p["agree"], p["false_admit"],
                     p["false_refuse"], p["regret_us"], p["regret_p50_us"],
                     p["regret_pct"]))
    print("-> " + os.path.join(OUT, "grid_regret.json"))


if __name__ == "__main__":
    main()
