#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Screen archived SDUD 2024 prefix for new NDC scope candidates (P2-2)."""
import collections, csv, io, json, os, sys
P = r"E:\certis_data\sdud2024.csv"
EXIST = {"70010001101", "43547040650", "00228306111", "00002245780"}
TARGETS = [25000, 50000, 100000, 200000, 300000]
agg = collections.defaultdict(lambda: [0, 0, 0, 0, set()])  # units, rx, rows, nonzero, quarters

def num(x):
    try:
        return int(float((x or "0").replace(",", "").strip()))
    except Exception:
        return 0

with io.open(P, encoding="utf-8-sig", errors="replace", newline="") as f:
    rd = csv.reader(f)
    hdr = next(rd)
    col = {h.strip(): i for i, h in enumerate(hdr)}
    i_ndc = col["NDC"]; i_u = col["Units Reimbursed"]; i_r = col["Number of Prescriptions"]; i_q = col["Quarter"]
    bad = 0
    for row in rd:
        if len(row) < len(hdr):
            bad += 1
            continue
        c = row[i_ndc].strip()
        if not c:
            continue
        u = num(row[i_u]); r = num(row[i_r])
        if r <= 0 or u <= 0:
            continue
        a = agg[c]
        a[0] += u; a[1] += r; a[2] += 1; a[3] += 1; a[4].add(row[i_q].strip())
    print("ndcs", len(agg), "bad_short_rows", bad)

cands = []
for c, (u, r, rows, nz, qs) in agg.items():
    if c in EXIST:
        continue
    cands.append(dict(ndc=c, units=int(u), rx=int(r), rows=int(rows),
                      quarters=sorted(qs), mean_units_per_rx=round(u / r, 3) if r else None))
# nearest-volume candidates for each target
chosen = []
used = set()
for tgt in TARGETS:
    pool = [x for x in cands if x["ndc"] not in used and x["mean_units_per_rx"] and x["mean_units_per_rx"] >= 1.5 and len(x["quarters"]) >= 1]
    pool.sort(key=lambda x: abs(x["rx"] - tgt))
    for x in pool[:4]:
        x = dict(x); x["target_rx"] = tgt
        chosen.append(x); used.add(x["ndc"])
print(json.dumps(chosen, indent=1))
os.makedirs(r"E:\审稿意见", exist_ok=True)
out = r"E:\审稿意见\P2-2_SDUD候选NDC_firstpass.json"
json.dump(dict(source=P, total_ndcs=len(agg), candidates=chosen), open(out, "w"), indent=1)
print("->", out)