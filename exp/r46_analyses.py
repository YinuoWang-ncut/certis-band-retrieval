#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The r46 checks that were recomputed from the stored records, not re-timed.

Five blocks, all read-only:

  1. transfer     -- fit the decision tuple on one layout, score the held-out
                     cells of every other layout (the 6 x 6 matrix of Sect. 6.4);
  2. mcnemar      -- the fitted criterion against a constant k/n < 0.25 cutoff on
                     the same 2,940 cells (b, c, exact two-sided p, regret);
  3. obligations  -- B vs R on the 28 cells of Table 7 after removing the probe
                     and/or the write-back from the band's clock;
  4. exits        -- the three exits of the policy over the 600 corrections:
                     empty certificate, n-only veto, probe (policy600.json);
  5. robustness   -- the spans already stored for the third host, the held-out
                     CMS quarter, leave-one-process-out and the width grid.

Run from the release root:

    python exp/r46_analyses.py

It writes exp/out/r46_analyses.json.  No timing, no corpus, no network.
"""
import json
import os

from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
ORDER = ["numpy", "pyloop", "sqlite", "java c2", "java c1", "java int"]


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


def heldout_cells(doc, target):
    """The 490 cells of the three held-out instances for one layout."""
    cells = []
    for it in doc["instances"][1:]:
        b = it["backends"][target]
        tR = {int(k): v for k, v in b["tR"].items()}
        tB = {int(k): v for k, v in b["tB"].items()}
        for n in sorted(tR):
            for k in sorted(tB):
                cells.append((n, k, tR[n], tB[k]))
    return cells


def transfer(doc):
    rows, matrix = {}, {}
    for fit in ORDER:
        coef = doc["instances"][0]["backends"][fit]["coef"]
        row = []
        for target in ORDER:
            cells = heldout_cells(doc, target)
            ok = sum(1 for n, k, r, b in cells
                     if (b < r) == ((coef["dp"] + k) < coef["kappa"] * n))
            row.append(round(100.0 * ok / len(cells), 1))
        matrix[fit] = row
        rows[fit] = dict(coef=coef, cells=len(heldout_cells(doc, ORDER[0])))
    diag = [matrix[l][i] for i, l in enumerate(ORDER)]
    off = [matrix[a][j] for a in ORDER for j, b in enumerate(ORDER) if a != b]
    return dict(labels=ORDER, matrix=matrix, rows=rows,
                diagonal_mean=round(sum(diag) / len(diag), 1),
                off_diagonal_mean=round(sum(off) / len(off), 1),
                off_diagonal_min=min(off), off_diagonal_max=max(off),
                cells_per_layout=rows[ORDER[0]]["cells"])


def mcnemar(doc):
    total = crit_ok = cut_ok = 0
    b = c = 0
    wrong_crit = wrong_cut = denom = 0.0
    for target in ORDER:
        coef = doc["instances"][0]["backends"][target]["coef"]
        for n, k, r, bb in heldout_cells(doc, target):
            win = bb < r
            pred_c = (coef["dp"] + k) < coef["kappa"] * n
            pred_q = (k / n) < 0.25
            total += 1
            crit_ok += pred_c == win
            cut_ok += pred_q == win
            if pred_c != win:
                wrong_crit += abs(bb - r)
            if pred_q != win:
                wrong_cut += abs(bb - r)
            denom += r
            if pred_c == win and pred_q != win:
                b += 1
            if pred_q == win and pred_c != win:
                c += 1
    p = binomtest(b, b + c, 0.5).pvalue
    return dict(cells=total,
                criterion_right=crit_ok,
                criterion_pct=round(100.0 * crit_ok / total, 2),
                cutoff_right=cut_ok,
                cutoff_pct=round(100.0 * cut_ok / total, 2),
                cutoff="k/n < 0.25",
                b=b, c=c, discordant=b + c, net=b - c,
                mcnemar_p_exact_two_sided=p,
                criterion_regret_pct=round(100.0 * wrong_crit / denom, 2),
                cutoff_regret_pct=round(100.0 * wrong_cut / denom, 2))


def obligations():
    doc = load("exp", "out", "e2e_breakeven.json")
    cells = doc["cells"]

    def arm(c, name):
        return c["arms"][name]["p50"]["med"]

    def stage(c, name):
        return c["stages"][name]["p50"]["med"]

    regimes = {
        "full": (lambda c: arm(c, "B"), lambda c: arm(c, "R")),
        "no_probe_on_band": (lambda c: stage(c, "B_ve") + stage(c, "MAINT"),
                             lambda c: arm(c, "R")),
        "no_write_back": (lambda c: stage(c, "Q") + stage(c, "B_ve"),
                          lambda c: stage(c, "R_ve")),
        "verification_only": (lambda c: stage(c, "B_ve"),
                              lambda c: stage(c, "R_ve")),
    }
    base = [arm(c, "B") < arm(c, "R") for c in cells]
    out = {}
    for name, (bfn, rfn) in regimes.items():
        wins = [bfn(c) < rfn(c) for c in cells]
        flips = sum(1 for i, w in enumerate(wins) if w != base[i])
        out[name] = dict(band_wins=sum(wins), cells=len(cells), flips_vs_full=flips)
    return out


def exits():
    p = load("exp", "out", "policy600.json")
    out = dict(
        n_corr=p["n_corr"],
        veto=p["below_floor"],
        probe=p["probes_bought"],
        band_by_9=p["band_by_9"],
        band_inside_veto=p["band_inside_veto"],
        fixed_ratio=p["ratio_to_fixed"]["fixed"],
        probe_ratio=p["ratio_to_fixed"]["probe9"],
        veto_ratio=p["ratio_to_fixed"]["veto10"],
    )
    out["admit"] = p["n_corr"] - out["veto"] - out["probe"]
    return out


def robustness():
    third = load("exp", "out", "third_host.json")
    held = load("exp", "out", "heldout_cms.json")
    lopo = load("exp", "out", "lopo.json")["summary"]
    lay = load("exp", "out", "layout.json")
    widths = {}
    for row in lay["rows"]:
        cells = row["cells"]
        widths[str(row["n"])] = dict(
            band_wins=sum(1 for c in cells if c["ratio"] < 1),
            cells=len(cells),
            ratio_min=round(min(c["ratio"] for c in cells), 3),
            ratio_max=round(max(c["ratio"] for c in cells), 3),
            k=row["k"])
    return dict(
        third_host=dict(median=third["median"], span=third["span"],
                        reference=third["reference"],
                        inside_reference_span=third["inside_reference_span"]),
        heldout_cms=dict(
            calibration_agree=round(100 * held["baseline_calibration"]["agree_median"], 1),
            calibration_regret=round(held["baseline_calibration"]["extra_pct_of_fixed"], 2),
            heldout_agree=round(100 * held["heldout"]["agree_median"], 1),
            heldout_regret=round(held["heldout"]["extra_pct_of_fixed"], 2),
            heldout_pooled=round(100 * held["heldout"]["agree_pooled"], 1),
            calibration_pooled=round(100 * held["baseline_calibration"]["agree_pooled"], 1)),
        lopo=dict(median=round(100 * lopo["lopo_agree_median"], 1),
                  pooled=round(100 * lopo["lopo_agree_pooled"], 1),
                  extra_pct=round(lopo["extra_pct_of_scope_sum"], 2)),
        widths=widths)


def main():
    doc = load("exp", "n0_holdout", "n0_holdout.json")
    result = dict(
        transfer=transfer(doc),
        mcnemar=mcnemar(doc),
        obligations=obligations(),
        exits=exits(),
        robustness=robustness(),
    )
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "r46_analyses.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print("wrote", path)
    print("transfer diagonal mean", result["transfer"]["diagonal_mean"],
          "off-diagonal mean", result["transfer"]["off_diagonal_mean"])
    m = result["mcnemar"]
    print("criterion %s%% vs cutoff %s%%, b=%d c=%d p=%.4f, regret %s%% vs %s%%"
          % (m["criterion_pct"], m["cutoff_pct"], m["b"], m["c"],
             m["mcnemar_p_exact_two_sided"],
             m["criterion_regret_pct"], m["cutoff_regret_pct"]))
    print("obligations", result["obligations"])
    print("exits", result["exits"])


if __name__ == "__main__":
    main()