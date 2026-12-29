#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Second-pass SDUD candidate stats: expanded n, q90/q60, distinct caps."""
import collections, csv, io, json, os
import numpy as np
P = r"E:\certis_data\sdud2024.csv"
first = json.load(open(r"E:\审稿意见\P2-2_SDUD候选NDC_firstpass.json"))
codes = {c["ndc"] for c in first["candidates"]}

def num(x):
    try:
        return int(float((x or "0").replace(",", "").strip()))
    except Exception:
        return 0

rows = collections.defaultdict(list)
with io.open(P, encoding="utf-8-sig", errors="replace", newline="") as f:
    rd = csv.reader(f)
    hdr = next(rd)
    col = {h.strip(): i for i, h in enumerate(hdr)}
    i_ndc = col["NDC"]; i_u = col["Units Reimbursed"]; i_r = col["Number of Prescriptions"]
    for row in rd:
        if len(row) < len(hdr):
            continue
        c = row[i_ndc].strip()
        if c not in codes:
            continue
        u = num(row[i_u]); r = num(row[i_r])
        if u > 0 and r > 0:
            rows[c].append((u, r))

out = []
for x in first["candidates"]:
    c = x["ndc"]
    rs = rows.get(c, [])
    if not rs:
        continue
    vals = []
    for u, r in rs:
        b, rem = divmod(u, r)
        b = max(1, b)
        vals.append(np.full(r, b, dtype=np.int32))
        if rem:
            vals.append(np.full(rem, b + 1, dtype=np.int32))
    v = np.concatenate(vals)
    n = int(len(v))
    q90 = int(np.quantile(v, 0.90)); q60 = int(np.quantile(v, 0.60))
    # approximate k for the band around the two caps: units > min(O,A) and <= ... use tails
    y = dict(x)
    y.update(n_expanded=n, q90=q90, q60=q60, distinct_caps=bool(q90 != q60),
             k_gt_q90=int((v > q90).sum()), k_gt_q60=int((v > q60).sum()),
             max_units=int(v.max()), min_units=int(v.min()),
             mean_expanded=float(v.mean()))
    out.append(y)

# mark selections: choose candidates with distinct caps, nearest target, excluding existing
print("n with distinct caps", sum(x["distinct_caps"] for x in out))
for x in out:
    print(x["ndc"], "target", x["target_rx"], "rx", x["rx"], "n", x["n_expanded"],
          "q90", x["q90"], "q60", x["q60"], "distinct", x["distinct_caps"])
json.dump(out, open(r"E:\审稿意见\P2-2_SDUD候选NDC_secondpass.json", "w"), indent=1)