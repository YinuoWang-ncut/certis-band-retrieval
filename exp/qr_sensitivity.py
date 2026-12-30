"""Q_R sensitivity on the T9 replay cells (401 and 6,969 rows).

Q_R is an extra scope-discovery cost added to path R. Holding the measured
band path fixed, a cell with paired median difference D = T_B - T_R(0) flips
to the band once Q_R > D. Computed from exp/out/e2e_breakeven.json.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "exp", "out", "e2e_breakeven.json")
OUT = os.path.join(ROOT, "exp", "out", "qr_sensitivity.json")

with open(SRC, encoding="utf-8") as fh:
    data = json.load(fh)

rows = []
for c in data["cells"]:
    if c["n"] not in (401, 6969) or c["k"] <= 0:
        continue
    pb = c["paired_BR"]
    rows.append({
        "cell": c["tag"],
        "n": c["n"],
        "k": c["k"],
        "ratio_med": round(float(pb["ratio_med"]), 4),
        "threshold_qr_us": round(float(pb["diff_med"]), 3),
        "threshold_ci_us": [round(float(x), 3) for x in pb["diff_ci"]],
        "already_band_favored_at_qr0": float(pb["diff_med"]) < 0,
    })

by_n = {}
for n in (401, 6969):
    rr = [r for r in rows if r["n"] == n]
    pos = [r["threshold_qr_us"] for r in rr if not r["already_band_favored_at_qr0"]]
    by_n[str(n)] = {
        "cells": rr,
        "all_cells": len(rr),
        "already_band_favored_at_qr0": sum(1 for r in rr if r["already_band_favored_at_qr0"]),
        "flip_threshold_us_min": min(pos) if pos else None,
        "flip_threshold_us_max": max(pos) if pos else None,
    }

out = {
    "source": "exp/out/e2e_breakeven.json",
    "definition": "Q_R added to path R only; threshold = paired median T_B - T_R(0). A cell flips to band when Q_R exceeds its threshold; negative threshold means already band-favored at Q_R=0.",
    "by_n": by_n,
    "at_qr_us": {
        "1500": {
            "401_band_favored": sum(1 for r in rows if r["n"] == 401 and r["threshold_qr_us"] < 1500),
            "6969_band_favored": sum(1 for r in rows if r["n"] == 6969 and r["threshold_qr_us"] < 1500),
        },
        "2000": {
            "401_band_favored": sum(1 for r in rows if r["n"] == 401 and r["threshold_qr_us"] < 2000),
            "6969_band_favored": sum(1 for r in rows if r["n"] == 6969 and r["threshold_qr_us"] < 2000),
        },
    },
}
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
print("wrote", OUT)
print(json.dumps(out["by_n"]["401"], indent=1)[:700])
print(json.dumps(out["by_n"]["6969"], indent=1)[:700])
print(out["at_qr_us"])
