#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cross-batch correctness of the maintained support state.

What this file covers, and what was already covered elsewhere
-------------------------------------------------------------
The review asked to check four things against the shipped tests before adding
any: threshold endpoints (tests/test_cap_endpoint.py: units at C, C+1, C+2),
voids (tests/test_theorems.py T8: SUM/COUNT decrement, a median does not),
the two-state flip rule (T2), and a stale index after a value move (T9).  What
no test exercised is *two batches in a row*: the mask of the second batch is
only correct if the support count (sigma) was written back by the first batch
for every band member -- including the members the first batch did *not*
turn into flips.  A system that updates only its Boolean verdict (or only the
flips it emitted) passes every single-batch test and misses flips in the next
batch.

Cases
-----
X1  support 2 -> 1 in batch 1 with the verdict unchanged; batch 2 removes the
    last support and must flip.  Counterfactual: stale sigma misses the flips.
X2  a batch that moves a cap and moves it back (10 -> 20 -> 10): the net delta
    is empty, while each step's own delta is not -- so a batch-level net check
    is not a replacement for the per-correction check.
X3  threshold endpoints on this axis: unit == new cap (no flip), unit ==
    new cap + 1 and unit == old cap (flip), unit == old cap + 1 (violated
    before and after: no flip).
X4  the effective range of a rule version: claims dated before the new
    version takes effect are not re-judged, so membership in the band is
    necessary but not sufficient.

  python tests/test_cross_batch.py      writes exp/out/cross_batch.json
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "exp", "out")

VERBOSE = "-v" in sys.argv
RESULTS = []


def report(name, ok, detail):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)
    if VERBOSE or not ok:
        for line in detail:
            print("      " + line)


class Mini:
    """The paper's cap model, one code: a line is violated by a rule iff
    unit > cap and the line is not overridden; sigma is the number of rules
    that violate it (-1 when overridden); the verdict is sigma >= 1.

    One correction moves one rule's cap.  Band = lines with unit in
    (min(old,new), max(old,new)].  Tightening (new < old): a band member gains
    support, it flips iff sigma was 0.  Loosening (new > old): a band member
    loses support, it flips iff sigma was 1.  Maintenance: sigma changes by
    one for EVERY non-overridden band member, flip or not.
    """

    def __init__(self, units, caps, override=None):
        self.u = [int(x) for x in units]
        self.caps = [int(x) for x in caps]
        self.ov = list(override) if override is not None else [False] * len(self.u)
        self.sigma = [self._support(i) for i in range(len(self.u))]

    def _support(self, i):
        if self.ov[i]:
            return -1
        return sum(1 for c in self.caps if self.u[i] > c)

    def verdict(self):
        return [int(s >= 1) for s in self.sigma]

    def apply(self, rule, old, new, maintain=True):
        assert self.caps[rule] == old
        lo, hi = min(old, new), max(old, new)
        tight = new < old
        s_star = 0 if tight else 1
        cand = [i for i, u in enumerate(self.u) if lo < u <= hi]
        flips = [i for i in cand if self.sigma[i] == s_star]
        if maintain:
            d = 1 if tight else -1
            for i in cand:
                if self.sigma[i] >= 0:
                    self.sigma[i] += d
        self.caps[rule] = new
        return sorted(flips)


def truth_verdicts(units, caps, override=None):
    ov = override or [False] * len(units)
    return [int((not ov[i]) and any(units[i] > c for c in caps))
            for i in range(len(units))]


def x1_two_batch_support():
    units, caps = [3, 1, 3], [2, 2]
    m = Mini(units, caps)
    v0 = m.verdict()
    sig0 = m.sigma[:]
    d1 = m.apply(0, 2, 5)                 # r1 loosens: support 2 -> 1
    v1 = m.verdict()
    sig1 = m.sigma[:]
    d2 = m.apply(1, 2, 5)                 # r2 loosens: support 1 -> 0
    v2 = m.verdict()
    sig2 = m.sigma[:]

    ok1 = (v0 == truth_verdicts(units, [2, 2]) and v1 == truth_verdicts(units, [5, 2])
           and v2 == truth_verdicts(units, [5, 5]))
    ok1 = ok1 and d1 == [] and v1 == v0          # support moved, verdict did not
    ok1 = ok1 and sig1 == [1, 0, 1] and sig0 == [2, 0, 2]
    ok1 = ok1 and d2 == [0, 2] and v2 == [0, 0, 0] and sig2 == [0, 0, 0]
    report("X1a batch 1 moves support 2->1 with the verdict unchanged; batch 2 flips",
           ok1, ["sigma %s -> %s -> %s" % (sig0, sig1, sig2),
                 "verdict %s -> %s -> %s" % (v0, v1, v2),
                 "delta1 %s (must be []), delta2 %s (must be [0, 2])" % (d1, d2)])

    # counterfactual: a system that does not write sigma back after batch 1
    m2 = Mini(units, caps)
    m2.apply(0, 2, 5, maintain=False)
    stale_sigma = m2.sigma[:]
    d2_stale = m2.apply(1, 2, 5, maintain=False)
    truth_d2 = sorted(i for i in range(len(units)) if v1[i] != v2[i])
    missed = sorted(set(truth_d2) - set(d2_stale))
    report("X1b stale sigma (no write-back) misses the batch-2 flips",
           stale_sigma == [2, 0, 2] and d2_stale == [] and missed == [0, 2],
           ["stale sigma before batch 2: %s (s* = 1, none matches)"
            % stale_sigma,
            "delta2 with stale sigma: %s; missed %s of %s"
            % (d2_stale, missed, truth_d2)])
    return ok1 and stale_sigma == [2, 0, 2] and d2_stale == [] and missed == [0, 2]


def x2_batch_cancels():
    units, caps = [5, 15, 25], [10]
    m = Mini(units, caps)
    v0 = m.verdict()
    d_a = m.apply(0, 10, 20)              # 15: violated -> compliant
    v_mid = m.verdict()
    d_b = m.apply(0, 20, 10)              # 15: compliant -> violated
    v_end = m.verdict()
    net_empty = (v0 == v_end)
    ok = (v0 == truth_verdicts(units, [10]) and v_end == v0
          and v_mid == truth_verdicts(units, [20]) and v_mid != v0
          and d_a == [1] and d_b == [1] and net_empty)
    report("X2 10 -> 20 -> 10 in one batch: net delta empty, step deltas not",
           ok, ["verdict %s -> %s -> %s" % (v0, v_mid, v_end),
                "step deltas %s then %s; net empty %s" % (d_a, d_b, net_empty)])
    return ok


def x3_endpoints():
    units, caps = [2, 3, 4, 5], [4]
    m = Mini(units, caps)
    v0 = m.verdict()
    d = m.apply(0, 4, 2)                   # tightening 4 -> 2: band (2, 4] = {3, 4}
    v1 = m.verdict()
    tv0, tv1 = truth_verdicts(units, [4]), truth_verdicts(units, [2])
    truth_d = sorted(i for i in range(len(units)) if tv0[i] != tv1[i])
    ok = (v0 == tv0 and v1 == tv1 and d == truth_d == [1, 2]
          and 0 not in d and 3 not in d)
    report("X3 endpoints: unit == new cap no flip; new+1 and old cap flip; old+1 not",
           ok, ["units %s, cap 4 -> 2, delta %s, truth %s" % (units, d, truth_d)])
    return ok


def x4_valid_range():
    """A claim dated d is judged by the version whose [eff, del) holds d.
    Before: v1 (cap 9) on [0, inf).  After: v1 on [0, 100), v2 (cap 19) on
    [100, inf).  Cap 9 -> 19 is the same move as theta 10 -> 20; unit 15 lies
    in the band by value, but only claims dated >= 100 are re-judged."""
    INF = 10 ** 9
    before = [(0, INF, 9)]
    after = [(0, 100, 9), (100, INF, 19)]

    def judge(date, unit, versions):
        for a, b, c in versions:
            if a <= date < b:
                return int(unit > c)
        return 0

    claims = [(0, 50, 15), (1, 99, 15), (2, 100, 15), (3, 150, 15), (4, 120, 25)]
    v0 = [judge(d, u, before) for _, d, u in claims]
    v1 = [judge(d, u, after) for _, d, u in claims]
    delta = [i for i in range(len(claims)) if v0[i] != v1[i]]
    band_only = [i for i, (_, d, u) in enumerate(claims) if 9 < u <= 19]
    ok = delta == [2, 3] and band_only == [0, 1, 2, 3] and 4 not in delta
    report("X4 a claim dated before the new version's eff is not re-judged",
           ok, ["delta %s (truth: ids 2 and 3 only); by value in the band: %s"
                % (delta, band_only),
                "claims: %s" % claims])
    return ok


def main():
    ok = True
    ok &= x1_two_batch_support()
    ok &= x2_batch_cancels()
    ok &= x3_endpoints()
    ok &= x4_valid_range()
    npass = sum(1 for _, o in RESULTS if o)
    res = dict(cases=[dict(name=n, ok=o) for n, o in RESULTS],
               passed=npass, total=len(RESULTS))
    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "cross_batch.json"), "w", encoding="utf-8",
                 newline="\n") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    print("\n%d / %d passed" % (npass, len(RESULTS)))
    return 0 if npass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())