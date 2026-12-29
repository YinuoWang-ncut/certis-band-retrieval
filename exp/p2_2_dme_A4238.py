#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P2-2: additional DME scope from 2024 Q1 -> Q2 MUE move, A4238 (1 -> 3 cap)."""
import argparse, json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_dme_boundary as B

B.CODES = [("A4238", 69696)]
B.OLD_CAP, B.NEW_CAP, B.AUX_CAP = 1, 3, 2
B.M.CAP_OLD, B.M.CAP_NEW, B.M.AUX_CAP = 1, 3, 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=60)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--single", action="store_true")
    ap.add_argument("--out", default=r"E:\审稿意见\P2-2_e1_dme_A4238.json")
    a = ap.parse_args()
    if a.single:
        p = B.one_process(a.reps, a.seed)
        print(json.dumps(p))
        return
    parts = []
    for p in range(3):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--single",
                            "--reps", str(a.reps), "--seed", str(1000 + p)],
                           check=True, capture_output=True, text=True)
        parts.append(json.loads(r.stdout))
    _, rows = B.aggregate(parts)
    out = dict(source=dict(programme="DME Supplier Services MUE",
                           mue_move="1 -> 3 (2024 Q1 -> 2024 Q2)",
                           scopes=["A4238"], processes=3, reps=a.reps),
               checks=parts[0]["checks"], rows=rows)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()