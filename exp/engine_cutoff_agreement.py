"""Free cutoff baseline on the 12 engine cells (r91 -> r92 report FM-1).

The cutoff rule uses no fitted parameter: predict the band iff k / n < 0.25.
Agreement is scored against the recorded `band_wins` flag in the two whole-
obligation JSON files.  Writes exp/out/engine_cutoff.json.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CUTOFF = 0.25


def score(path, label):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    rows = []
    agree = 0
    for cell in data["rows_data"]:
        k_over_n = cell["k"] / cell["n"]
        predicted = k_over_n < CUTOFF
        measured = bool(cell["band_wins"])
        hit = predicted == measured
        agree += int(hit)
        rows.append({
            "tag": cell["tag"],
            "n": cell["n"],
            "k": cell["k"],
            "k_over_n": round(k_over_n, 6),
            "predicted_band": predicted,
            "measured_band_wins": measured,
            "agree": hit,
        })
    return {
        "engine": data["engine"],
        "cells": len(rows),
        "agree": agree,
        "misses": len(rows) - agree,
        "answers": rows,
    }


def main():
    result = {
        "rule": "predict band iff k/n < 0.25",
        "cutoff": CUTOFF,
        "metric": "agreement with recorded band_wins (p50 B/R; paired median agrees on every cell)",
        "engines": {
            "SQLite": score(os.path.join(OUT, "sqlite_obligation.json"), "sqlite"),
            "PostgreSQL": score(os.path.join(OUT, "pg_obligation.json"), "postgresql"),
        },
    }
    dst = os.path.join(OUT, "engine_cutoff.json")
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    for name, eng in result["engines"].items():
        print(name, eng["agree"], "/", eng["cells"])
    print("wrote", dst)


if __name__ == "__main__":
    main()
