#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P2-2 appendix tables from exp/out/p2_1_lopo_calibration.json.

Writes exp/out/p2_1_tables.tex: Table A8 (margin bins), Table A9
(calibration), Table A10 (regret CDF against always-R, oracle regret CDF).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
d = json.load(open(os.path.join(OUT, "p2_1_lopo_calibration.json"), encoding="utf-8"))


def pct(x):
    return "%.1f" % (100 * x)


def fi(n):
    return "{:,}".format(n).replace(",", "{,}")


L = []
L.append(r"% ---- Table A8: margin bins ----")
L.append(r"\begin{table}[h]" "\n" r"\centering")
L.append(r"\caption{Leave-one-process-out margin bins on the 13,800 replay decisions. "
         r"$m=\kappa n-k-\Delta p$ with the tuple fitted on the other 22 processes, "
         r"bin edges in units of $n$; band-win rate $=1[t_B<t_R]$ with Wilson 95\% interval; "
         r"criterion B: share of decisions in which Eq.~(9) chooses the band. "
         r"Source: \texttt{exp/p2\_1\_calibration.py} $\to$ \texttt{exp/out/p2\_1\_lopo\_calibration.json}.}"
         "\n" r"\label{tab:A8}" "\n" r"\begin{tabular}{@{}lrrrr@{}}" "\n" r"\toprule")
L.append(r"$m/n$ range & $n$ & band wins & band-win rate \% [95\% CI] & criterion B \\")
L.append(r"\midrule")
for i, b in enumerate(d["margin_bins"]):
    lo, hi = b["lo"], b["hi"]
    if i == 0:
        rng = "$<%.2f$" % hi
    elif i == len(d["margin_bins"]) - 1:
        rng = r"$\geq%.2f$" % lo
    else:
        rng = "$[%.3f,%.3f)$" % (lo, hi)
    L.append("%s & %s & %s & %s\\,[%s, %s] & %s \\\\" % (
        rng, fi(b["n"]), fi(b["wins"]), pct(b["band_win_rate"]),
        pct(b["ci95"][0]), pct(b["ci95"][1]), pct(b["criterion_B_rate"])))
L.append("\\bottomrule" "\n" "\\end{tabular}" "\n" "\\end{table}")
L.append("")

m = d["metrics"]
L.append(r"% ---- Table A9: calibration ----")
L.append(r"\begin{table}[h]" "\n" r"\centering")
L.append(r"\caption{Leave-one-process-out calibration of the margin score $x=m/n$ "
         r"(label $y=1[t_B<t_R]$, base rate 14.21\%). Top: fit quality. "
         r"Bottom: the ten isotonic bins (mean predicted probability vs observed rate, "
         r"Wilson 95\% interval). Platt: $\mathrm{sigmoid}(a+bx)$, $a=-1.140$, $b=3.159$, "
         r"fitted on all 13,800 decisions.}"
         "\n" r"\label{tab:A9}" "\n" r"\begin{tabular}{@{}lrrrr@{}}" "\n" r"\toprule")
L.append(r" & Brier & log-loss & 10-bin ECE & AUC \\" "\n" r"\midrule")
for name, key in (("isotonic", "isotonic_loo"), ("Platt", "platt_loo")):
    mm = m[key]
    L.append("%s & %.3f & %.3f & %.3f & %.3f \\\\" % (
        name, mm["brier"], mm["logloss"], mm["ece10"], mm["auc"]))
L.append(r"\midrule" "\n" r"bin & $n$ & mean predicted & observed \% & 95\% CI \\" "\n" r"\midrule")
for i, b in enumerate(d["isotonic_calibration_bins"], 1):
    L.append("%d & %s & %.3f & %s & [%s, %s] \\\\" % (
        i, fi(b["n"]), b["mean_pred"], pct(b["obs_rate"]),
        pct(b["obs_ci95"][0]), pct(b["obs_ci95"][1])))
L.append("\\bottomrule" "\n" "\\end{tabular}" "\n" "\\end{table}")
L.append("")

rg = d["regret"]
orc = d["oracle_regret"]
cb = rg["cluster_bootstrap_95ci"]
L.append(r"% ---- Table A10: regret CDF ----")
L.append(r"\begin{table}[h]" "\n" r"\centering")
L.append(r"\caption{Regret CDF on the 13,800 leave-one-process-out decisions. "
         r"$\Delta=T_{\mathrm{criterion}}-T_R$: the criterion is cheaper on 613 decisions "
         r"(4.44\%, cluster 95\% CI 4.10--4.76), costlier on 1,089 (7.89\%, 7.57--8.23), "
         r"equal on 12,098 (87.67\%); net $+0.42\%$ of $\sum T_R$ (0.22--0.66\%). "
         r"Bottom: oracle regret (cost minus $\min(T_R,T_B)$) CDF at $\mu$s thresholds and "
         r"its total as a share of $\sum T_R$.}")
L.append(r"\label{tab:A10}" "\n" r"\begin{tabular}{@{}lrrrrrrrrrrr@{}}" "\n" r"\toprule")
L.append(r"Threshold $\Delta/T_R$ \% & $-25$ & $-10$ & $-5$ & $-2$ & $-1$ & $0$ & $1$ & $2$ & $5$ & $10$ & $25$ \\" "\n" r"\midrule")
want = [-25.0, -10.0, -5.0, -2.0, -1.0, 0.0, 1.0, 2.0, 5.0, 10.0, 25.0]
cdf = dict((c["threshold"], c["cdf"]) for c in rg["cdf_rel_pct"])
L.append(r"$P(\Delta/T_R\le\cdot)$ & " + " & ".join("%.2f" % (100 * cdf[t]) for t in want) + r" \\")
L.append("\\bottomrule" "\n" "\\end{tabular}" "\n" r"\vspace{4pt}" "\n" r"\begin{tabular}{@{}lrrrrrrr@{}}" "\n" r"\toprule")
L.append(r"Oracle regret, $\mu$s & $0$ & $10$ & $20$ & $50$ & $100$ & $500$ & total \% of $\sum T_R$ \\" "\n" r"\midrule")
th = [0.0, 10.0, 20.0, 50.0, 100.0, 500.0]
ca = dict((c["threshold"], c["cdf"]) for c in orc["cdf_criterion_us"])
al = dict((c["threshold"], c["cdf"]) for c in orc["cdf_always_R_us"])
L.append("criterion & " + " & ".join("%.2f" % (100 * ca[t]) for t in th)
         + r" & %.2f \\" % orc["pct_criterion_of_sum_tR"])
L.append("always-R & " + " & ".join("%.2f" % (100 * al[t]) for t in th)
         + r" & %.2f \\" % orc["pct_always_R_of_sum_tR"])
L.append("\\bottomrule" "\n" "\\end{tabular}" "\n" "\\end{table}")

txt = "\n".join(L) + "\n"
open(os.path.join(OUT, "p2_1_tables.tex"), "w", encoding="utf-8", newline="\n").write(txt)
print(txt)