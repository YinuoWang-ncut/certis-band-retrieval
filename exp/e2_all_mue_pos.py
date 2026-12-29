#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""E2: certificate coverage over all available 2020-2026 MUE transitions.

Practitioner: 17 public releases (2020Q1-2022Q2 consecutive, 2023Q1,
2025Q1, 2025Q4, 2026Q1-Q4); only calendar-consecutive release pairs are
counted as transitions.  DME Supplier: 12 releases 2024Q1-2026Q4.
Certificate: S - L + 1 < l with L=B (Practitioner) or L=K claims (DME).
Outputs exp/out/e2_all_mue_pos.json.
"""
import collections, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from delta import mue_table
from utilization import DATA, read_groups
from fm1_dme_programme import parse_mue_zip, DME

OUT = os.path.join(HERE, "out", "e2_all_mue_pos.json")
PRA_HIST = os.path.join(DATA, "mue_hist")
MUE = os.path.join(DATA, "mue")
PRA = [("2020q1", os.path.join(PRA_HIST, "pra_202001.zip")),
       ("2020q2", os.path.join(PRA_HIST, "pra_202004.zip")),
       ("2020q3", os.path.join(PRA_HIST, "pra_202007.zip")),
       ("2020q4", os.path.join(PRA_HIST, "pra_202010.zip")),
       ("2021q1", os.path.join(PRA_HIST, "pra_202101.zip")),
       ("2021q2", os.path.join(PRA_HIST, "pra_202104.zip")),
       ("2021q3", os.path.join(PRA_HIST, "pra_202107.zip")),
       ("2021q4", os.path.join(PRA_HIST, "pra_202110.zip")),
       ("2022q1", os.path.join(PRA_HIST, "pra_202201.zip")),
       ("2022q2", os.path.join(PRA_HIST, "pra_202204.zip")),
       ("2023q1", os.path.join(PRA_HIST, "pra_202301.zip")),
       ("2025q1", os.path.join(MUE, "mue_2025q1_pra.zip")),
       ("2025q4", os.path.join(MUE, "mue_2025q4_pra.zip")),
       ("2026q1", os.path.join(MUE, "mue_2026q1_pra.zip")),
       ("2026q2", os.path.join(MUE, "mue_2026q2_pra.zip")),
       ("2026q3", os.path.join(MUE, "mue_2026q3_pra.zip")),
       ("2026q4", os.path.join(MUE, "mue_2026q4_pra.zip"))]
DME_Q = ["2024q1", "2024q2", "2024q3", "2024q4", "2025q1", "2025q2",
         "2025q3", "2025q4", "2026q1", "2026q2", "2026q3", "2026q4"]


def consecutive(a, b):
    ya, qa = int(a[:4]), int(a[-1])
    yb, qb = int(b[:4]), int(b[-1])
    return (yb * 4 + qb - 1) - (ya * 4 + qa - 1) == 1


def verdict(groups, lo, hi, use_claims=False):
    if not groups:
        return "unobserved", 0, 0
    can = False; over = 0; inside = 0
    for s, l in groups:
        c = max(1, l)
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


def transitions(tables, labels):
    ev = []
    for a, b in zip(labels, labels[1:]):
        if not consecutive(a, b):
            continue
        ta, tb = tables[a], tables[b]
        for c in sorted(ta):
            if c in tb and ta[c] > 0 and tb[c] > ta[c]:
                ev.append({"period": "%s->%s" % (a, b), "code": c,
                           "from": int(ta[c]), "to": int(tb[c])})
    return ev


def tally(rows):
    t = collections.Counter(r["verdict"] for r in rows)
    up = len(rows)
    return {"upward_moves": up, "codes": len({r["code"] for r in rows}),
            "certified_empty": int(t["necessarily_empty"]),
            "undecided": int(t["undecided"]),
            "inside_on_the_mean": int(t["inside_on_the_mean"]),
            "forced_overtake": int(t["forced_overtake"]),
            "unobserved": int(t["unobserved"]),
            "certified_share": round(t["necessarily_empty"] / float(up), 4) if up else 0.0,
            "certified_codes": sorted({r["code"] for r in rows if r["verdict"] == "necessarily_empty"})}


def main():
    # Practitioner
    pt = {lab: mue_table(p) for lab, p in PRA}
    pe = transitions(pt, [lab for lab, _ in PRA])
    codes = {e["code"] for e in pe}
    groups, nlines = read_groups(codes)
    by = collections.defaultdict(list)
    for (_npi, c), (s, b) in groups.items():
        by[c].append((s, b))
    for e in pe:
        v, ins, ov = verdict(by.get(e["code"], []), e["from"] + 1, e["to"] + 1)
        e.update(verdict=v, groups=len(by.get(e["code"], [])), groups_inside=ins, groups_over=ov)
    p_periods = collections.OrderedDict()
    for a, b in zip([x[0] for x in PRA], [x[0] for x in PRA][1:]):
        if consecutive(a, b):
            k = "%s->%s" % (a, b)
            p_periods[k] = tally([r for r in pe if r["period"] == k])

    # DME
    dt = {q: parse_mue_zip(os.path.join(DME, "dme_%s.zip" % q)) for q in DME_Q}
    de = transitions(dt, DME_Q)
    dc = {e["code"] for e in de}
    dby = collections.defaultdict(list)
    for code in dc:
        fp = os.path.join(DME, "api_cache", code + ".json")
        if not os.path.exists(fp):
            continue
        rows = json.load(io.open(fp, encoding="utf-8-sig"))
        agg = collections.defaultdict(lambda: [0, 0])
        for row in rows:
            npi = str(row.get("Suplr_NPI", "")).strip()
            try:
                s = int(float(str(row.get("Tot_Suplr_Srvcs", "")).replace(",", "")))
                k = int(float(str(row.get("Tot_Suplr_Clms", "")).replace(",", "")))
            except ValueError:
                continue
            if s > 0 and k > 0:
                agg[npi][0] += s; agg[npi][1] += k
        dby[code] = [(v[0], v[1]) for v in agg.values()]
    for e in de:
        v, ins, ov = verdict(dby.get(e["code"], []), e["from"] + 1, e["to"] + 1, True)
        e.update(verdict=v, groups=len(dby.get(e["code"], [])), groups_inside=ins, groups_over=ov)
    d_periods = collections.OrderedDict()
    for a, b in zip(DME_Q, DME_Q[1:]):
        k = "%s->%s" % (a, b)
        d_periods[k] = tally([r for r in de if r["period"] == k])

    res = {"source": {"practitioner_releases": [x[0] for x in PRA],
                      "practitioner_provider_rows": nlines,
                      "dme_releases": DME_Q,
                      "dme_utility_cache_codes": len([c for c in dc if c in dby]),
                      "dme_transition_codes": len(dc)},
           "practitioner": {"overall": tally(pe), "by_period": p_periods, "events": pe},
           "dme": {"overall": tally(de), "by_period": d_periods, "events": de}}
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({"practitioner": res["practitioner"]["overall"],
                      "dme": res["dme"]["overall"],
                      "dme_coverage": [res["source"]["dme_utility_cache_codes"], res["source"]["dme_transition_codes"]]}, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()