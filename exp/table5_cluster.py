"""Process-cluster intervals for Table 5 (T9, n=412,875, six non-empty cells).

Reads the archived aggregate e2e_breakeven.json and reports the three
per-process paired median ratios, a t interval over those three cluster-level
medians (df=2), and their min/median/max. No new timing is run.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "exp", "out", "e2e_breakeven.json")
OUT = os.path.join(ROOT, "exp", "out", "table5_cluster.json")

try:
    from scipy.stats import t as tdist
    tcrit = float(tdist.ppf(0.975, 2))
except Exception:
    tcrit = 4.302652729911275

with open(SRC, encoding="utf-8") as fh:
    data = json.load(fh)

cells = []
for c in data["cells"]:
    if c["n"] != 412875 or c["k"] <= 0:
        continue
    pb = c["paired_BR"]
    vals = [float(p["ratio_med"]) for p in pb["per_process"]]
    n = len(vals)
    mean = sum(vals) / n
    var = sum((v - mean) ** 2 for v in vals) / (n - 1)
    sd = var ** 0.5
    half = tcrit * sd / (n ** 0.5)
    svals = sorted(vals)
    med = svals[n // 2] if n % 2 else 0.5 * (svals[n // 2 - 1] + svals[n // 2])
    cells.append({
        "cell": c["tag"],
        "n": c["n"],
        "k": c["k"],
        "paired_median_180": round(float(pb["ratio_med"]), 6),
        "process_medians": [round(v, 6) for v in vals],
        "cluster_mean": round(mean, 6),
        "cluster_sd": round(sd, 6),
        "t_ci95": [round(mean - half, 6), round(mean + half, 6)],
        "min": round(svals[0], 6),
        "median": round(med, 6),
        "max": round(svals[-1], 6),
        "range": round(svals[-1] - svals[0], 6),
    })

out = {
    "source": "exp/out/e2e_breakeven.json",
    "method": "3 processes x 60 reps; bracket is a 95% t interval over the three per-process paired median ratios (df=2); point is the pooled paired median over 180 pairs",
    "tcrit_df2": round(tcrit, 6),
    "cells": cells,
    "max_range": round(max(c["range"] for c in cells), 6),
    "max_upper": round(max(c["t_ci95"][1] for c in cells), 6),
    "min_lower": round(min(c["t_ci95"][0] for c in cells), 6),
}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
print("wrote", OUT, "cells", len(cells), "max_upper", out["max_upper"], "max_range", out["max_range"])
