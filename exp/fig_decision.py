#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fig. 1: the decision map -- where the band pays, on cells no fit has seen.

Why this figure
---------------
The paper's one-sentence answer is a line, k + dp < kappa n, and its evidence is
a held-out prediction: a tuple fitted on one instance, applied whole to three
instances it has never seen, picks the arm the stopwatch chose on 89.2% of
2,940 (n, k) cells (Sect. 6.4, `exp/n0_holdout/analyze.py`).  Until this file
existed that sentence lived in prose on page 9.  Page 1 should show the whole
claim in one look: the winners form two regions separated by a line, the line
is per layout because kappa is (0.03 to 1.72), and where the fixed charge is
positive the floor n0 = dp/kappa shades out the small scopes.

What is plotted
---------------
Six panels, one per bare layout of Table 6 (numpy, python loop, sqlite rows,
JVM C2, JVM C1, JVM interpreter), in a 3 x 2 block the width of one column.  In
each panel the 490 cells of the three held-out instances: x is log10 n (scope
rows), y is k (band candidates, log), and a dot is coloured by the arm the
stopwatch measured faster -- blue band, orange scope recompute.  The three
instances' grids are drawn side by side with a small horizontal offset (0.05
decades per instance) so their dots do not lie on top of each other.  The
dashed line is the criterion of eq. (9) with the tuple fitted on the first
instance (F): (dp + k) < kappa n; the grey band and its hairline are n < n0 for
the two layouts whose dp is positive.

This script only reads and counts.  No timing is done here: every tR and tB
comes from `exp/n0_holdout/n0_holdout.json`, the stored record of the corrected
instrument.  It writes `exp/out/decision_map.json` (the counts the caption and
Sect. 6.4 print) and `exp/out/figs/fig_decision.{pdf,png}`; with CERTIS_PAPER
set, both are copied to the manuscript directory as well.

  python exp/fig_decision.py          # writes exp/out/figs/fig_decision.{pdf,png}
"""
import argparse
import json
import os
import shutil

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                    # noqa: E402

plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FIGS = os.path.join(OUT, "figs")
PAPER = os.environ.get("CERTIS_PAPER")
SRC = os.path.join(HERE, "n0_holdout", "n0_holdout.json")

DPI = 400
W_IN, H_IN = 3.35, 1.50      # drawn at \\columnwidth (241.6 pt), so 6 pt here is 6 pt on the page
ORDER = ["numpy", "pyloop", "sqlite", "java c2", "java c1", "java int"]
TITLE = {"numpy": "numpy array", "pyloop": "python loop", "sqlite": "sqlite rows",
         "java c2": "JVM C2", "java c1": "JVM C1", "java int": "JVM interp."}
BAND = "#0072B2"
SCOPE = "#D55E00"
JIT = 0.05                   # decades of x between the three held-out instances
N_LO, K_LO = 64, 6.0
N_HI, K_HI = 65536, 4.2e4


def cells(doc):
    """The held-out cells per layout, scored by the tuple fitted on instance 0."""
    insts = doc["instances"]
    fit = insts[0]
    out = {}
    for lay in ORDER:
        c0 = fit["backends"][lay]["coef"]
        rec = []
        for j, it in enumerate(insts[1:]):
            b = it["backends"][lay]
            tR = {int(k): v for k, v in b["tR"].items()}
            tB = {int(k): v for k, v in b["tB"].items()}
            for n in sorted(tR):
                for k in sorted(tB):
                    rec.append(dict(inst=j, n=n, k=k, tR=tR[n], tB=tB[k],
                                    win=tB[k] < tR[n],
                                    pred=(c0["dp"] + k) < c0["kappa"] * n))
        out[lay] = dict(coef=c0, cells=rec)
    return out


def tally(C):
    """Counts the caption prints: cells, agreement, regret over the six panels."""
    tot = right = 0
    num = den = 0.0
    per = {}
    for lay in ORDER:
        rec = C[lay]["cells"]
        ok = sum(1 for r in rec if r["win"] == r["pred"])
        bad = [r for r in rec if r["win"] != r["pred"]]
        num_l = sum(abs(r["tB"] - r["tR"]) for r in bad)
        den_l = sum(r["tR"] for r in rec)
        per[lay] = dict(cells=len(rec), right=ok, agree_pct=round(100.0 * ok / len(rec), 2),
                        band_wins=int(sum(1 for r in rec if r["win"])),
                        false_admit=int(sum(1 for r in bad if r["pred"])),
                        false_refuse=int(sum(1 for r in bad if not r["pred"])),
                        regret_pct=round(100.0 * num_l / den_l, 2),
                        regret_ms=round(num_l / 1e6, 1), recompute_ms=round(den_l / 1e6, 1),
                        kappa=C[lay]["coef"]["kappa"], dp=C[lay]["coef"]["dp"],
                        n0=round(C[lay]["coef"]["n0"], 1))
        tot += len(rec)
        right += ok
        num += num_l
        den += den_l
    return dict(cells=tot, right=right, agree_pct=round(100.0 * right / tot, 2),
                wrong=tot - right, regret_pct=round(100.0 * num / den, 2),
                regret_ms=round(num / 1e6, 1), recompute_ms=round(den / 1e6, 1),
                per_layout=per)


def draw(C):
    fig = plt.figure(figsize=(W_IN, H_IN))
    left, right0 = 0.098, 0.992
    bottom, top = 0.175, 0.935
    gapx, gapy = 0.030, 0.150
    pw = (right0 - left - gapx * 2) / 3
    ph = ((top - bottom) - gapy) / 2
    xs0, xs1 = np.log10(N_LO), np.log10(N_HI)
    for i, lay in enumerate(ORDER):
        r, c = divmod(i, 3)
        ax = fig.add_axes([left + c * (pw + gapx), top - (r + 1) * ph - r * gapy, pw, ph])
        c0 = C[lay]["coef"]
        kap, dp, n0 = c0["kappa"], c0["dp"], c0["n0"]
        if n0 > N_LO:
            ax.axvspan(xs0 - 0.12, np.log10(min(n0, N_HI)), color="0.75", alpha=0.55,
                       lw=0, zorder=0)
            ax.axvline(np.log10(n0), color="0.25", lw=0.55, zorder=1)
        rec = C[lay]["cells"]
        xs_d = [np.log10(z["n"]) + (z["inst"] - 1) * JIT for z in rec]
        ys_d = [z["k"] for z in rec]
        cs_d = [BAND if z["win"] else SCOPE for z in rec]
        ax.scatter(xs_d, ys_d, s=4.2, c=cs_d, marker="o", linewidths=0, zorder=3)
        xs = np.linspace(xs0, xs1, 240)
        ks = kap * 10 ** xs - dp
        ok = ks > 0
        ax.plot(xs[ok], ks[ok], color="k", lw=0.75, ls=(0, (3.2, 1.5)), zorder=4)
        ax.set_xlim(xs0 - 0.12, xs1 + 0.12)
        ax.set_yscale("log")
        ax.set_ylim(K_LO, K_HI)
        ax.set_xticks([2, 3, 4])
        ax.set_yticks([10, 100, 1000, 10000])
        if r == 1:
            ax.set_xticklabels(["$10^2$", "$10^3$", "$10^4$"], fontsize=6.0)
        else:
            ax.set_xticklabels([])
        if c == 0:
            ax.set_yticklabels(["$10^1$", "$10^2$", "$10^3$", "$10^4$"], fontsize=6.0)
        else:
            ax.tick_params(axis="y", labelleft=False)
        ax.set_title(TITLE[lay], fontsize=6.2, pad=1.8)
        ax.tick_params(axis="both", which="major", length=1.8, width=0.5, pad=1.0)
        ax.tick_params(axis="both", which="minor", length=0)
        for s in ax.spines.values():
            s.set_linewidth(0.5)
    fig.text(0.545, 0.010, "scope size $n$, rows (log)", ha="center", va="bottom",
             fontsize=6.2)
    fig.text(0.008, 0.555, "$k$, band candidates", ha="center", va="center", rotation=90,
             fontsize=6.2)
    os.makedirs(FIGS, exist_ok=True)
    for ext in ("pdf", "png"):
        dest = os.path.join(FIGS, "fig_decision." + ext)
        fig.savefig(dest, dpi=DPI)
        print("wrote exp/out/figs/fig_decision." + ext)
        if PAPER and os.path.isdir(PAPER):
            shutil.copyfile(dest, os.path.join(PAPER, "fig_decision." + ext))
            print("  copied to %s" % PAPER)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(OUT, "decision_map.json"))
    a = ap.parse_args()
    doc = json.load(open(SRC, encoding="utf-8"))
    C = cells(doc)
    T = tally(C)
    draw(C)
    T["source"] = "exp/n0_holdout/n0_holdout.json (instances 1..3 scored by the tuple of instance 0)"
    T["quantity"] = "measured winner = tB(k) < tR(n); prediction = dp + k < kappa n, per layout"
    T["layout_in_figure"] = "fig_decision: 3 x 2 panels, log10 n (x) against k (y), one per bare layout"
    json.dump(T, open(a.out, "w"), indent=1)
    print("wrote exp/out/decision_map.json")
    print("cells %d  right %d  agree %.2f%%  wrong %d  regret %.2f%% (%.1f / %.1f ms)"
          % (T["cells"], T["right"], T["agree_pct"], T["wrong"], T["regret_pct"],
             T["regret_ms"], T["recompute_ms"]))
    for lay in ORDER:
        p = T["per_layout"][lay]
        print("  %-9s cells %d  agree %5.2f%%  band wins %d  false admit %d  refuse %d"
              % (lay, p["cells"], p["agree_pct"], p["band_wins"], p["false_admit"],
                 p["false_refuse"]))


if __name__ == "__main__":
    main()