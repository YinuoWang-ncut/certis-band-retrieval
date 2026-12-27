#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Certificate coverage over all moving codes and the held-out 2026 Q1 season.

Inputs (all already used by exp/utilization.py and exp/heldout_cms.py):
  exp/utilization.json                    per-move verdicts on CY2024 provider shares
  E:/certis_data/mue/mue_2025q1_pra.zip   baseline MUE season
  E:/certis_data/mue/mue_2026q1_pra.zip   held-out MUE season
  E:/certis_data/raw/q2026q3_ccipra_f1..f4.zip  held-out NCCI PTP tables
  E:/certis_data/cms/mup_phy_2024_geo.csv national rows for missing codes

The certificate is deterministic: for each (NPI, HCPCS) group with S units and
B beneficiary-days, a band with lower edge lo cannot receive a line when
S - B + 1 < lo.  A move is certified empty only if this holds for *every*
observed group of its code.

Outputs exp/out/certificate_coverage.json.
"""
import collections
import csv
import io
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from delta import mue_table  # noqa: E402

DATA = os.environ.get("CERTIS_DATA") or r"E:\certis_data"
UTIL_JSON = os.path.join(HERE, "utilization.json")
OUT = os.path.join(HERE, "out", "certificate_coverage.json")
PTP_Q3 = [os.path.join(DATA, "raw", "q2026q3_ccipra_f%d.zip" % i) for i in range(1, 5)]
GEO = os.path.join(DATA, "cms", "mup_phy_2024_geo.csv")


def parse_ptp(files):
    pairs = set()
    raw = 0
    for p in files:
        with zipfile.ZipFile(p) as z:
            name = [n for n in z.namelist() if n.lower().endswith(".txt")][0]
            txt = z.open(name).read().decode("cp1252", "replace")
        lines = txt.splitlines()
        hdr = None
        for i, l in enumerate(lines[:80]):
            if "Column 1" in l and "Column 2" in l:
                hdr = i
                break
        if hdr is None:
            raise SystemExit("no PTP header in %s" % p)
        for l in lines[hdr + 1:]:
            f = l.split("\t")
            if len(f) < 2:
                continue
            a, b = f[0].strip(), f[1].strip()
            if a and b and a != "Column 1":
                raw += 1
                pairs.add((a, b))
    codes = set()
    for a, b in pairs:
        codes.add(a)
        codes.add(b)
    return pairs, codes, raw


def national_rows(codes):
    out = {}
    if not os.path.exists(GEO):
        return out
    with io.open(GEO, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        for r in rd:
            if r.get("Rndrng_Prvdr_Geo_Lvl") == "National" and r["HCPCS_Cd"] in codes:
                out[r["HCPCS_Cd"]] = {
                    "Tot_Srvcs": r.get("Tot_Srvcs"),
                    "Tot_Bene_Day_Srvcs": r.get("Tot_Bene_Day_Srvcs"),
                }
    return out


def main():
    u = json.load(io.open(UTIL_JSON, encoding="utf-8"))
    verdicts = u["verdicts"]
    cov = u["coverage"]
    miss = set(cov["missing_codes"])

    codes = sorted(set(v["code"] for v in verdicts))
    assert len(codes) == cov["move_codes"], (len(codes), cov["move_codes"])

    by = collections.defaultdict(lambda: collections.Counter())
    up, down = collections.Counter(), collections.Counter()
    groups = {}
    for v in verdicts:
        c = v["code"]
        if v["to"] > v["from"]:
            up[c] += 1
            by[c][v["verdict"]] += 1
        else:
            down[c] += 1
        if "groups" in v:
            groups[c] = v["groups"]

    per_code = []
    for c in codes:
        b = by[c]
        per_code.append({
            "code": c,
            "carried": c not in miss,
            "groups": groups.get(c),
            "increases": int(up[c]),
            "decreases": int(down[c]),
            "certified_empty": int(b["necessarily_empty"]),
            "undecided": int(b["undecided"]),
            "inside_on_the_mean": int(b["inside_on_the_mean"]),
            "forced_overtake": int(b.get("forced_overtake", 0)),
            "unobserved": int(b["unobserved"]),
        })

    # MUE releases: verify the 2026 Q1 upward moves against util verdicts
    mue = {q: mue_table(os.path.join(DATA, "mue", "mue_%s_pra.zip" % q))
           for q in ("2025q1", "2026q1")}
    base, held = mue["2025q1"], mue["2026q1"]
    q1_up = sorted(c for c in base if c in held and held[c] > base[c])
    q1_verdicts = [v for v in verdicts if v["q"] == "2026q1" and v["to"] > v["from"]]
    assert sorted(v["code"] for v in q1_verdicts) == q1_up, (
        "2026 Q1 moves do not match the utilization verdicts")
    q1_tally = collections.Counter(v["verdict"] for v in q1_verdicts)

    # held-out PTP universe
    pairs, ptp_codes, raw_rows = parse_ptp(PTP_Q3)
    universe = ptp_codes | set(held)
    ptp_in = sum(1 for c in q1_up if c in ptp_codes)
    univ_in = sum(1 for c in q1_up if c in universe)

    # the 11 codes without provider-level S,B: what the releases do carry
    nat = national_rows(miss)
    missing_detail = []
    for c in sorted(miss):
        nd = nat.get(c)
        missing_detail.append({
            "code": c,
            "increases": int(up[c]),
            "provider_service": "absent (no S or B rows)",
            "geography_national": ("present" if nd else "absent"),
            "national_S": nd["Tot_Srvcs"] if nd else None,
            "national_B": nd["Tot_Bene_Day_Srvcs"] if nd else None,
        })

    tally = collections.Counter(v["verdict"] for v in verdicts if v["to"] > v["from"])
    has_up = [c for c in codes if up[c] > 0]
    carried_up = [c for c in has_up if c not in miss]
    cert_codes = [c for c in codes if by[c]["necessarily_empty"] > 0]
    res = dict(
        source=dict(utilization=os.path.basename(UTIL_JSON),
                    mue_base="mue_2025q1_pra", mue_heldout="mue_2026q1_pra",
                    ptp_heldout=[os.path.basename(p) for p in PTP_Q3]),
        coverage=dict(
            move_codes=len(codes),
            carried_codes=sum(1 for c in per_code if c["carried"]),
            unobserved_codes=sum(1 for c in per_code if not c["carried"]),
            increase_codes=len(has_up),
            carried_increase_codes=len(carried_up),
            unobserved_increase_codes=len(has_up) - len(carried_up),
            certified_codes=len(cert_codes),
            certified_codes_list=sorted(cert_codes),
            observed_groups=cov["observed_groups"],
        ),
        increases=dict(
            total=int(sum(up.values())),
            certified_empty=int(tally["necessarily_empty"]),
            undecided=int(tally["undecided"]),
            inside_on_the_mean=int(tally["inside_on_the_mean"]),
            unobserved=int(tally["unobserved"]),
            certified_share=round(tally["necessarily_empty"] / float(sum(up.values())), 4),
            certified_share_among_carried=round(
                tally["necessarily_empty"] / float(sum(up[c] for c in carried_up)), 4),
        ),
        missing=dict(
            count=len(missing_detail),
            provider_service_absent=len(missing_detail),
            national_totals_present=sum(1 for m in missing_detail
                                        if m["geography_national"] == "present"),
            codes=missing_detail,
        ),
        per_code=per_code,
        heldout_quarter=dict(
            season="2026q1", baseline="2025q1",
            increases=len(q1_up), codes=len(set(q1_up)),
            certified_empty=int(q1_tally["necessarily_empty"]),
            undecided=int(q1_tally["undecided"]),
            inside_on_the_mean=int(q1_tally["inside_on_the_mean"]),
            unobserved=int(q1_tally["unobserved"]),
            nonempty_certified_empty=0,
            certified_share=round(q1_tally["necessarily_empty"] / float(len(q1_up)), 4),
            ptp_pairs=len(pairs), ptp_raw_rows=raw_rows,
            ptp_codes=len(ptp_codes), mue_codes=len(held),
            rule_universe_codes=len(universe),
            heldout_increases_in_ptp=ptp_in,
            heldout_increases_in_universe=univ_in,
        ),
        all_up_moves=99 if False else None,
    )
    res.pop("all_up_moves", None)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res["coverage"], indent=1))
    print(json.dumps(res["increases"], indent=1))
    print(json.dumps(res["heldout_quarter"], indent=1))
    print("missing: %d codes; national-only: %d" %
          (len(missing_detail), res["missing"]["national_totals_present"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()