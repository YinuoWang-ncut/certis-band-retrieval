#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Table 10: the external scopes under the frozen tuple.

All inputs live in exp/out and are produced by the timing scripts in exp/:
  e1_dme_boundary.json   DME Supplier Services, three codes (e1_dme_boundary.py)
  e1_dme_A4238.json      DME Supplier Services, fourth code (quarter moved)
  e1_sdud.json           Medicaid SDUD, three NDCs (e1_sdud.py)
  e1_sdud_expanded.json  Medicaid SDUD, four further NDCs (e1_sdud_expanded.py)
  e1_sdud_fresh.json     Medicaid SDUD, three independent NDCs (e1_sdud_fresh.py)
  e1_dme_boundary.json also carries the DME programme's own boundary fit; that
  fit is reported here as dme_refit and is in sample (three of the four DME
  scopes are its fitting set), so it is never used for a verdict.

The frozen tuple is the order-controlled calibration record (Table 7, record 2)
fitted on the generated-claim calibration runs only: no CMS scope is used to
fit it.  B if k + delta_p < kappa * n, else R (Eq. 9).
"""
import json, os, statistics
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out")
KAPPA = 0.21433178912801265
DELTA_P = 127.39693895502255
CUT = 0.25
DENS_ORDER = {"zero": 0, "sparse": 1, "dense": 2, "heavy": 3}


def load(name):
    p = os.path.join(OUT_DIR, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def verdict(k, n):
    return "B" if k + DELTA_P < KAPPA * n else "R"


def excess(pred, meas, ratio):
    if pred == meas:
        return 0.0
    return (1.0 - ratio) if meas == "B" else (ratio - 1.0)


def dme_scopes():
    out = []
    for name in ("e1_dme_boundary.json", "e1_dme_A4238.json"):
        d = load(name)
        if not d:
            continue
        for r in d["rows"]:
            n, k, ratio = r["n"], r["k"], r["ratio"]
            lo = r["B_range"][0] / r["R_range"][1]
            hi = r["B_range"][1] / r["R_range"][0]
            out.append(dict(programme="DME", scope=r["code"], n=n, k=k, dens=k / n, ratio=ratio,
                            ci=[lo, hi], ci_kind="3-process range",
                            measured="B" if ratio < 1 else "R",
                            criterion=verdict(k, n), cutoff="B" if k / n < CUT else "R"))
    return out


def sdud_scopes(name):
    d = load(name)
    if not d:
        return []
    g = defaultdict(list)
    for c in d["cells"]:
        g[(c["code"], c["dens"])].append(c)
    out = []
    for (code, dens), cs in sorted(g.items(), key=lambda x: (x[0][0], DENS_ORDER[x[0][1]])):
        ratio = statistics.median([c["ratio_med"] for c in cs])
        lo = min(c["ratio_ci"][0] for c in cs)
        hi = max(c["ratio_ci"][1] for c in cs)
        n, k = cs[0]["n"], cs[0]["k"]
        out.append(dict(programme="SDUD", scope=f"{code}/{dens}", n=n, k=k, dens=k / n, ratio=ratio,
                        ci=[lo, hi], ci_kind="shape envelope",
                        measured="B" if ratio < 1 else "R",
                        criterion=verdict(k, n), cutoff="B" if k / n < CUT else "R"))
    return out


def finish(scopes):
    for s in scopes:
        s["ambiguous"] = bool(s["ci"][0] <= 1.0 <= s["ci"][1])
        s["verdict3"] = "tie" if s["ambiguous"] else s["measured"]
        s["ok_criterion"] = s["criterion"] == s["measured"]
        s["ok_cutoff"] = s["cutoff"] == s["measured"]
        s["excess_criterion"] = excess(s["criterion"], s["measured"], s["ratio"])
        s["excess_cutoff"] = excess(s["cutoff"], s["measured"], s["ratio"])
    return scopes


def summarise(scopes, seed=20261229, B=20000):
    nS = len(scopes)
    okc = np.array([s["ok_criterion"] for s in scopes], float)
    okk = np.array([s["ok_cutoff"] for s in scopes], float)
    ec = np.array([s["excess_criterion"] for s in scopes])
    ek = np.array([s["excess_cutoff"] for s in scopes])
    unamb = [s for s in scopes if not s["ambiguous"]]
    S = dict(
        n_scopes=nS, n_ambiguous=sum(s["ambiguous"] for s in scopes),
        n_unambiguous=len(unamb),
        criterion_right=int(sum(s["ok_criterion"] for s in scopes)),
        cutoff_right=int(sum(s["ok_cutoff"] for s in scopes)),
        unambiguous_criterion_right=int(sum(s["ok_criterion"] for s in unamb)),
        unambiguous_cutoff_right=int(sum(s["ok_cutoff"] for s in unamb)),
        mean_excess_criterion=float(ec.mean()), mean_excess_cutoff=float(ek.mean()),
        dme_criterion_right=int(sum(s["ok_criterion"] for s in scopes if s["programme"] == "DME")),
        dme_cutoff_right=int(sum(s["ok_cutoff"] for s in scopes if s["programme"] == "DME")),
        sdud_criterion_right=int(sum(s["ok_criterion"] for s in scopes if s["programme"] == "SDUD")),
        sdud_cutoff_right=int(sum(s["ok_cutoff"] for s in scopes if s["programme"] == "SDUD")),
        criterion_fail=[s["scope"] for s in scopes if not s["ok_criterion"]],
        cutoff_fail=[s["scope"] for s in scopes if not s["ok_cutoff"]],
        ambiguous_scopes=[s["scope"] for s in scopes if s["ambiguous"]],
    )
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nS, (B, nS))
    S["acc_criterion_ci"] = [float(np.percentile(okc[idx].mean(1), 2.5)), float(np.percentile(okc[idx].mean(1), 97.5))]
    S["acc_cutoff_ci"] = [float(np.percentile(okk[idx].mean(1), 2.5)), float(np.percentile(okk[idx].mean(1), 97.5))]
    da = okc[idx].mean(1) - okk[idx].mean(1)
    dr = ek[idx].mean(1) - ec[idx].mean(1)
    S["acc_diff_ci"] = [float(np.percentile(da, 2.5)), float(np.percentile(da, 97.5))]
    S["regret_saving_ci"] = [float(np.percentile(dr, 2.5)), float(np.percentile(dr, 97.5))]
    S["excess_criterion_ci"] = [float(np.percentile(ec[idx].mean(1), 2.5)), float(np.percentile(ec[idx].mean(1), 97.5))]
    S["excess_cutoff_ci"] = [float(np.percentile(ek[idx].mean(1), 2.5)), float(np.percentile(ek[idx].mean(1), 97.5))]
    clusters = defaultdict(list)
    for i, s in enumerate(scopes):
        cl = ("DME", s["scope"]) if s["programme"] == "DME" else ("SDUD", s["scope"].split("/")[0])
        clusters[cl].append(i)
    keys = list(clusters)
    cidx = np.random.default_rng(seed + 1).integers(0, len(keys), (B, len(keys)))
    ac, rc, xc = [], [], []
    for row in cidx:
        ids = np.concatenate([clusters[keys[j]] for j in row])
        ac.append(okc[ids].mean() - okk[ids].mean())
        rc.append(ek[ids].mean() - ec[ids].mean())
        xc.append(ec[ids].mean() - ek[ids].mean())
    S["n_clusters"] = len(keys)
    S["cluster_acc_diff_ci"] = [float(np.percentile(ac, 2.5)), float(np.percentile(ac, 97.5))]
    S["cluster_regret_saving_ci"] = [float(np.percentile(rc, 2.5)), float(np.percentile(rc, 97.5))]
    S["cluster_excess_diff_ci"] = [float(np.percentile(xc, 2.5)), float(np.percentile(xc, 97.5))]
    return S


def annotate_fit(scopes, fresh=None):
    """Which reported fitting sets, if any, contain each scope.

    in_fit is True when the scope sits in the fitting set of a tuple the paper
    reports: the DME programme's own refit (the three rows of
    e1_dme_boundary.json: A6534, A6533, A6530) or the dev split of the path-B
    grid-search refit (p1_1_path_b.json, split.dev_scopes: A6534 plus the four
    SDUD NDCs of smallest code).  Neither the frozen tuple nor cutoff 0.25
    uses an external scope.
    """
    dm = load("e1_dme_boundary.json")
    refit = {r["code"] for r in dm["rows"]} if dm else set()
    pb = load("p1_1_path_b.json")
    dev = set(pb["split"]["dev_scopes"]) if pb else set()
    for s in scopes + (fresh or []):
        sets = []
        if s["programme"] == "DME" and s["scope"] in refit:
            sets.append("DME refit")
        if s["scope"] in dev:
            sets.append("path-B dev")
        s["fit_sets"] = sets
        s["in_fit"] = bool(sets)
    return scopes


def main():
    scopes = finish(dme_scopes() + sdud_scopes("e1_sdud.json") + sdud_scopes("e1_sdud_expanded.json"))
    fr = sdud_scopes("e1_sdud_fresh.json")
    summary = summarise(scopes)
    dm = load("e1_dme_boundary.json")
    b = dm["boundary"]
    # the DME programme's own fit: in sample for three of the four DME scopes
    sd = [s for s in scopes if s["programme"] == "SDUD"]
    refit = dict(kappa=b["kappa"], delta_p=b["delta_p"], n0_rows=b["n0_rows"],
                 fit_scopes=["A6534", "A6533", "A6530"],
                 dme_right_with_refit=sum((("B" if s["k"] + b["delta_p"] < b["kappa"] * s["n"] else "R") == s["measured"])
                                          for s in scopes if s["programme"] == "DME"),
                 sdud_right_with_refit=sum((("B" if s["k"] + b["delta_p"] < b["kappa"] * s["n"] else "R") == s["measured"])
                                           for s in sd),
                 note="fitted on A6534/A6533/A6530 (three of the four DME scopes): in-sample, not a verdict column")
    if fr:
        fr = finish(fr)
    annotate_fit(scopes, fr)
    summary["n_in_fit"] = int(sum(s["in_fit"] for s in scopes))
    summary["in_fit_scopes"] = [s["scope"] for s in scopes if s["in_fit"]]
    out = dict(frozen=dict(kappa=KAPPA, delta_p=DELTA_P,
                           source="order-controlled calibration record, Table 7 record 2"),
               summary=summary, dme_refit=refit, scopes=scopes)
    # independent NDC set, if the timing run is present
    if fr:
        out["fresh"] = dict(summary=summarise(fr, seed=20261230), scopes=fr)
    with open(os.path.join(OUT_DIR, "m6_scopes.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(summary, indent=1))
    if fr:
        print("FRESH", json.dumps(out["fresh"]["summary"], indent=1))
    for s in scopes + fr:
        print(f'{s["programme"]:4} {s["scope"]:22} n={s["n"]:7} k={s["k"]:7} r={s["ratio"]:.3f} '
              f'[{s["ci"][0]:.3f},{s["ci"][1]:.3f}] {s["verdict3"]:3} crit={s["criterion"]} cut={s["cutoff"]} '
              f'okc={int(s["ok_criterion"])} okk={int(s["ok_cutoff"])}')


if __name__ == "__main__":
    main()