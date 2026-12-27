#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FM-1: expand the held-out MUE season from one quarter to six public releases.

The baseline-relative population in exp/utilization.py compares every later
release with 2025 Q1.  Here we instead read the six public Practitioner MUE
releases as a chain of five consecutive quarterly edits (2025 Q1 -> 2025 Q4 ->
2026 Q1 -> 2026 Q2 -> 2026 Q3 -> 2026 Q4) and classify every upward edit with
the same aggregate certificate (S - B + 1 < l) against the CY2024 provider
groups.  This is the minimum E1 configuration requested by the isolated review.

Inputs:
  E:/certis_data/mue/mue_<q>_pra.zip          six public MUE releases
  E:/certis_data/cms/mup_phy_2024_prov_svc.csv CY2024 provider-level S, B
Output:
  exp/out/fm1_heldout_seasons.json
"""
import collections
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from delta import mue_table          # noqa: E402
from utilization import DATA, read_groups  # noqa: E402

Q = ["2025q1", "2025q4", "2026q1", "2026q2", "2026q3", "2026q4"]
MUE = os.path.join(DATA, "mue")
OUT = os.path.join(HERE, "out", "fm1_heldout_seasons.json")


def verdict_for(groups, lo, hi):
    """Same rule as exp/utilization.py, over (S, B) groups for one code."""
    if not groups:
        return "unobserved", 0, 0
    can = False
    over = 0
    inside = 0
    for s, d in groups:
        c = max(1, d)
        if s >= lo + c - 1:
            can = True
        mu = s / float(c)
        if mu >= lo:
            over += 1
        if lo <= mu < hi:
            inside += 1
    if not can:
        return "necessarily_empty", inside, over
    if inside:
        return "inside_on_the_mean", inside, over
    if over:
        return "forced_overtake", inside, over
    return "undecided", inside, over


def main():
    tables = {q: mue_table(os.path.join(MUE, "mue_%s_pra.zip" % q)) for q in Q}
    events = []
    for a, b in zip(Q, Q[1:]):
        ta, tb = tables[a], tables[b]
        for c in sorted(ta):
            if c in tb and tb[c] > ta[c]:
                events.append({"period": "%s->%s" % (a, b), "from_q": a, "to_q": b,
                               "code": c, "from": int(ta[c]), "to": int(tb[c])})
    codes = {e["code"] for e in events}
    groups, nlines = read_groups(codes)
    by_code = collections.defaultdict(list)
    for (npi, c), (s, d) in groups.items():
        by_code[c].append((s, d))

    per_event = []
    for e in events:
        lo, hi = e["from"] + 1, e["to"] + 1
        v, inside, over = verdict_for(by_code.get(e["code"], []), lo, hi)
        e2 = dict(e, verdict=v, groups=len(by_code.get(e["code"], [])),
                  groups_inside=inside, groups_over=over)
        per_event.append(e2)

    def tally(rows):
        t = collections.Counter(r["verdict"] for r in rows)
        return {
            "increases": len(rows),
            "codes": len({r["code"] for r in rows}),
            "certified_empty": int(t["necessarily_empty"]),
            "undecided": int(t["undecided"]),
            "inside_on_the_mean": int(t["inside_on_the_mean"]),
            "forced_overtake": int(t["forced_overtake"]),
            "unobserved": int(t["unobserved"]),
            "certified_share": round(t["necessarily_empty"] / float(len(rows)), 4) if rows else 0.0,
            "certified_codes": sorted({r["code"] for r in rows if r["verdict"] == "necessarily_empty"}),
        }

    by_period = collections.OrderedDict()
    for a, b in zip(Q, Q[1:]):
        key = "%s->%s" % (a, b)
        by_period[key] = tally([r for r in per_event if r["period"] == key])

    res = {
        "source": {
            "mue_releases": Q,
            "provider_service": os.path.basename(os.path.join(DATA, "cms", "mup_phy_2024_prov_svc.csv")),
            "provider_rows_read": nlines,
        },
        "overall": tally(per_event),
        "by_period": by_period,
        "per_event": per_event,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({"overall": res["overall"], "by_period": res["by_period"]}, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()