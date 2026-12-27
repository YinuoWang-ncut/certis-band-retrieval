#!/usr/bin/env python
"""Second public rule programme: DME Supplier Services MUE.

The Practitioner MUE analysis in fm1_heldout_seasons.py reads one CMS
programme.  This script repeats the same aggregate certificate on a different
public programme and a different provider type:

  * twelve quarterly DME Supplier Services MUE releases (2024 Q1--2026 Q4);
  * CY2024 Medicare DME, Devices & Supplies by Supplier and Service.

DME MUE tables use 0 for "no active cap"; edits from 0 to a positive value are
new caps, not upward edits, and are counted separately.  The utilization
release publishes Tot_Suplr_Srvcs S and Tot_Suplr_Clms K, not beneficiary
days.  Every claim has at least one line, so the line count L satisfies L>=K,
and the Practitioner proof applies unchanged with K in place of B:

    S - K + 1 < l   =>   no line reaches l, so [l, h) is certified empty.

Groups are (supplier NPI, HCPCS code); rental-indicator rows are summed, since
each claim belongs to one rental indicator.  Verdict labels match
exp/utilization.py so the two programmes are comparable cell by cell.
"""
import collections
import csv
import io
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.environ.get("CERTIS_DATA") or os.path.join(ROOT, "data")
DME = os.path.join(DATA, "dme")
Q = ["2024q1", "2024q2", "2024q3", "2024q4", "2025q1", "2025q2",
     "2025q3", "2025q4", "2026q1", "2026q2", "2026q3", "2026q4"]
OUT = os.path.join(HERE, "out", "fm1_dme_programme.json")
FULL_CSV = os.path.join(DME, "mup_dme_ry26_p05_v10_dy24_suphpr.csv")


def parse_mue_zip(path):
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
    lines = z.read(name).decode("cp1252", "replace").splitlines()
    start = next(i for i, l in enumerate(lines)
                 if l.startswith('"HCPCS') or l.startswith("HCPCS/"))
    rd = csv.reader(io.StringIO("\n".join(lines[start:])))
    next(rd)
    table = {}
    for row in rd:
        if len(row) < 2:
            continue
        code = row[0].strip().replace("\n", "")
        val = row[1].strip()
        if not code or not val:
            continue
        try:
            table[code] = int(float(val))
        except ValueError:
            pass
    return table


def _num(x):
    try:
        return int(float(str(x).replace(",", "").strip()))
    except (TypeError, ValueError):
        return 0


def read_groups(codes):
    """(code -> [(services S, claims K)]) and row/source counters."""
    by_code = collections.defaultdict(list)
    rows_read = 0
    if os.path.exists(FULL_CSV):
        source = os.path.basename(FULL_CSV)
        agg = collections.defaultdict(lambda: [0, 0])
        csv.field_size_limit(1 << 26)
        with open(FULL_CSV, "r", encoding="utf-8-sig", newline="") as f:
            rd = csv.DictReader(f)
            for row in rd:
                code = (row.get("HCPCS_Cd") or row.get("HCPCS Code") or "").strip()
                if code not in codes:
                    continue
                rows_read += 1
                npi = (row.get("Suplr_NPI") or row.get("Supplier NPI") or "").strip()
                s = _num(row.get("Tot_Suplr_Srvcs", ""))
                k = _num(row.get("Tot_Suplr_Clms", ""))
                if s > 0 and k > 0:
                    agg[(code, npi)][0] += s
                    agg[(code, npi)][1] += k
        for (code, _npi), (s, k) in agg.items():
            by_code[code].append((s, k))
        return by_code, rows_read, source

    cache = os.path.join(DME, "api_cache")
    if os.path.isdir(cache):
        files = [f for f in os.listdir(cache) if f.endswith(".json")]
        if files:
            for code in codes:
                fp = os.path.join(cache, code + ".json")
                if not os.path.exists(fp):
                    continue
                rows = json.load(io.open(fp, encoding="utf-8-sig"))
                agg = collections.defaultdict(lambda: [0, 0])
                for row in rows:
                    rows_read += 1
                    npi = str(row.get("Suplr_NPI", "")).strip()
                    s = _num(row.get("Tot_Suplr_Srvcs", ""))
                    k = _num(row.get("Tot_Suplr_Clms", ""))
                    if s > 0 and k > 0:
                        agg[npi][0] += s
                        agg[npi][1] += k
                by_code[code] = [(v[0], v[1]) for v in agg.values()]
            return by_code, rows_read, "api_cache (%d code files)" % len(files)

    raise SystemExit(
        "missing DME utilisation: put %s or api_cache/<CODE>.json under %s"
        % (os.path.basename(FULL_CSV), DME))


def verdict_for(groups, lo, hi):
    """Same rule as exp/utilization.py, with claims K as the line-count floor."""
    if not groups:
        return "unobserved", 0, 0
    can = False
    over = 0
    inside = 0
    for s, k in groups:
        if s >= lo + k - 1:
            can = True
        mu = s / float(k)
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
        "certified_codes": sorted({r["code"] for r in rows
                                   if r["verdict"] == "necessarily_empty"}),
    }


def main():
    tables = {q: parse_mue_zip(os.path.join(DME, "dme_%s.zip" % q)) for q in Q}
    events = []
    zero_up = 0
    for a, b in zip(Q, Q[1:]):
        ta, tb = tables[a], tables[b]
        for code in sorted(ta):
            if code not in tb:
                continue
            if ta[code] > 0 and tb[code] > ta[code]:
                events.append({"period": "%s->%s" % (a, b), "from_q": a, "to_q": b,
                               "code": code, "from": int(ta[code]), "to": int(tb[code])})
            elif ta[code] == 0 and tb[code] > 0:
                zero_up += 1
    codes = {e["code"] for e in events}
    groups, rows_read, util_source = read_groups(codes)
    by_code = {code: groups.get(code, []) for code in codes}

    per_event = []
    for e in events:
        lo, hi = e["from"] + 1, e["to"] + 1
        v, inside, over = verdict_for(by_code.get(e["code"], []), lo, hi)
        per_event.append(dict(e, verdict=v, groups=len(by_code.get(e["code"], [])),
                              groups_inside=inside, groups_over=over))

    by_period = collections.OrderedDict()
    for a, b in zip(Q, Q[1:]):
        key = "%s->%s" % (a, b)
        by_period[key] = tally([r for r in per_event if r["period"] == key])

    overall = tally(per_event)
    overall.update({
        "zero_to_positive_excluded": int(zero_up),
        "upward_edits_all": len(events) + int(zero_up),
        "carried_codes": len({r["code"] for r in per_event if r["groups"] > 0}),
    })
    res = {
        "source": {
            "mue_releases": Q,
            "mue_tables": "DME Supplier Services MUE, quarterly",
            "utilization": "Medicare DME, Devices & Supplies by Supplier and Service, CY2024",
            "utilization_file": "mup_dme_ry26_p05_v10_dy24_suphpr.csv",
            "utilization_source": util_source,
            "utilization_rows_read": rows_read,
            "certificate": "S - K + 1 < l; K = Tot_Suplr_Clms, S = Tot_Suplr_Srvcs",
        },
        "overall": overall,
        "by_period": by_period,
        "per_event": per_event,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=False)
    print(json.dumps({"overall": overall, "source": res["source"]}, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()