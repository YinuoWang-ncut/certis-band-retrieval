#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The adjudication unit: a claim line, or one service day (review, r75).

The review of the r73 manuscript raised one business-semantics question about
the aggregate certificate of Sect. 6.5: Medicare MUE carries an adjudication
indicator, and the judged quantity of an MAI-2/3 edit is the units on one
service day, not the units on one claim line.  Two one-unit lines on the same
day are each outside a cap move from 1 to 2, while the day total is inside it.
This file fixes what the shipped criterion does in exactly that case.

Cases
-----
D1  two one-unit lines, one service day, cap 1 -> 2: the line-level band is
    empty, the day-level band is not.  A line-level certifier and a day-level
    checker disagree, so the two statements are not the same statement.
D2  the same case through Eq. (11) with the published pair (S, B) = (2, 1):
    S - B + 1 = 2 is not < l = 2, so the criterion refuses.  Replacing B by the
    line count C = 2 would give 1 < 2 and certify: that substitution is the
    error the test guards, and the criterion does not make it.
D3  positive control: S = 3 over B = 3 days gives S - B + 1 = 1 < 2; a
    brute-force enumeration of every allocation of three units over three days
    (each day at least one unit) finds no day total of 2 or more.
D4  D1 at a second threshold (cap 2 -> 3): still a disagreement, so the point
    is not an artefact of l = 2.

  python tests/test_dos_unit.py        writes exp/out/dos_unit.json
"""
import io
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "exp", "out")
RESULTS = []


def report(name, ok, detail):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)
    if not ok or "-v" in sys.argv:
        for line in detail:
            print("      " + line)


def line_band(lines, lo, hi):
    """Lines whose own unit count lies in (lo, hi]."""
    return [i for i, u in enumerate(lines) if lo < u <= hi]


def day_band(lines, days, lo, hi):
    """Service days whose summed units lie in (lo, hi]."""
    tot = {}
    for u, d in zip(lines, days):
        tot[d] = tot.get(d, 0) + u
    return sorted(d for d, t in tot.items() if lo < t <= hi)


def allocate(total, k):
    """Every allocation of `total` positive integers over k days."""
    if k == 1:
        yield (total,)
        return
    for first in range(1, total - k + 2):
        for rest in allocate(total - first, k - 1):
            yield (first,) + rest


def d1_disagreement():
    lines = [1, 1]
    days = ["2026-01-05", "2026-01-05"]
    lb = line_band(lines, 1, 2)
    db = day_band(lines, days, 1, 2)
    report("D1 two one-unit lines on one day: line band empty, day band not",
           lb == [] and db == ["2026-01-05"],
           ["line band %s" % lb, "day band %s" % db,
            "line total %d, day total %d" % (sum(lines), 2)])


def d2_criterion_refuses():
    S, B, l = 2, 1, 2
    by_pair = S - B + 1
    by_lines = S - len([1, 1]) + 1
    report("D2 Eq. (11) on (S, B) = (2, 1) refuses; with C in place of B it would certify",
           by_pair >= l and by_lines < l,
           ["S-B+1 = %d, l = %d -> %s" % (by_pair, l, "refused" if by_pair >= l else "certified"),
            "S-C+1 = %d -> %s (not used by the paper)" % (by_lines,
                                                          "certified" if by_lines < l else "refused")])


def d3_positive_control():
    S, B, l = 3, 3, 2
    bad = []
    for alloc in allocate(S, B):
        if max(alloc) >= l:
            bad.append(alloc)
    report("D3 S = 3 over B = 3 days certifies empty, and no allocation contradicts it",
           (S - B + 1) < l and bad == [],
           ["S-B+1 = %d < l = %d" % (S - B + 1, l),
            "allocations with a day total >= 2: %d" % len(bad)])


def d4_second_threshold():
    lines = [1, 2]
    days = ["2026-02-02", "2026-02-02"]
    lb = line_band(lines, 2, 3)
    db = day_band(lines, days, 2, 3)
    report("D4 the same disagreement at cap 2 -> 3 (one line of 1, one of 2)",
           lb == [] and db == ["2026-02-02"],
           ["line band %s" % lb, "day band %s" % db])


def main():
    d1_disagreement()
    d2_criterion_refuses()
    d3_positive_control()
    d4_second_threshold()
    ok = all(v for _, v in RESULTS)
    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "dos_unit.json"), "w", encoding="utf-8") as fh:
        json.dump({"cases": [{"name": n, "pass": v} for n, v in RESULTS],
                   "passed": sum(1 for _, v in RESULTS if v), "total": len(RESULTS)}, fh, indent=1)
    print("%d/%d passed" % (sum(1 for _, v in RESULTS if v), len(RESULTS)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())