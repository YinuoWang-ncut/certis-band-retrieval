"""SNAP QC FY2024 pilot v2: natural scope + BBCE withdrawal (program-eligibility flip).

Verdict changed from gross-test predicate to program eligibility under a
documented counterfactual: state withdraws broad-based categorical eligibility
(BBCE). FNS QC FAQ #13: non-Pure-PA units categorically eligible through State
narrow/BBCE rules (CAT_ELIG 1-3, PURE_PA=0) may be coded as failing a Federal
test; such units could lose SNAP eligibility if the State's BBCE policy were
removed.

Flip set:
  FSGRTEST == 0  (fails Federal gross income test)
  AND PURE_PA == 0 (not pure cash PA, which remains categorically eligible)
  AND CAT_ELIG in {1,2,3}
  AND FSGRINC in band (GROSSCRN, 2*NETSCRN]  (uniform 200% FPL BBCE cap -> 130%
  FPL Federal gross screen)

Natural scope: STATENAME x FSUSIZE (490 scopes). Main cells are the natural
scopes nearest 401 and 6,969 rows (Virginia x size 1 = 405; all size 2 = 7,078).
Exact 401/6,969 cells are deterministic samples from those scopes for
row-count-matched robustness only.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    os.environ.get("SNAPQC_CSV", r"E:\datasets\snapqc\fy2024\qc_pub_fy2024.csv"))
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "out" / "snapqc_pilot_bbce_results.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

COLS = [
    "STATE", "STATENAME", "REGIONCD", "YRMONTH", "FSUSIZE", "FSGRINC",
    "GROSSCRN", "NETSCRN", "FSELDER", "FSDIS", "CAT_ELIG", "FSGRTEST",
    "FSNETEST", "FSBEN", "RAWBEN", "HWGT", "FYWGT", "PURE_PA", "TPOV",
]
df = pd.read_csv(DATA, usecols=COLS, low_memory=False)
assert len(df) == 44891
assert df[["FSUSIZE", "FSGRINC", "GROSSCRN", "NETSCRN", "HWGT", "FYWGT", "FSGRTEST", "PURE_PA", "CAT_ELIG"]].notna().all().all()

df["in_band"] = (df["FSGRINC"] > df["GROSSCRN"]) & (df["FSGRINC"] <= 2 * df["NETSCRN"])
df["bbce_fail_all"] = (df["FSGRTEST"] == 0) & (df["PURE_PA"] == 0) & (df["CAT_ELIG"].isin([1, 2, 3]))
df["flip"] = df["in_band"] & df["bbce_fail_all"]
df["flip_cat2_only"] = df["in_band"] & (df["FSGRTEST"] == 0) & (df["PURE_PA"] == 0) & (df["CAT_ELIG"] == 2)

field_checks = {}
for c in ["FSGRINC", "FSUSIZE", "GROSSCRN", "NETSCRN", "HWGT", "FYWGT", "FSGRTEST", "FSELDER", "CAT_ELIG", "PURE_PA"]:
    field_checks[c] = {"missing": int(df[c].isna().sum()), "dtype": str(df[c].dtype)}
field_checks["FSGRINC"].update({"min": float(df.FSGRINC.min()), "median": float(df.FSGRINC.median()), "max": float(df.FSGRINC.max())})
field_checks["HWGT"]["sum"] = round(float(df.HWGT.sum()), 2)
field_checks["FYWGT"]["sum"] = round(float(df.FYWGT.sum()), 2)

global_counts = {
    "n": int(len(df)),
    "fywgt_total": round(float(df.FYWGT.sum()), 2),
    "federal_gross_test_fail_FSGRTEST0": int((df.FSGRTEST == 0).sum()),
    "of_those_pure_PA": int(((df.FSGRTEST == 0) & (df.PURE_PA == 1)).sum()),
    "bbce_exit_candidates_all": int(df.bbce_fail_all.sum()),
    "bbce_exit_candidates_all_FYWGT": round(float(df.loc[df.bbce_fail_all, "FYWGT"].sum()), 2),
    "bbce_exit_candidates_all_FYWGT_pct": round(100 * float(df.loc[df.bbce_fail_all, "FYWGT"].sum() / df.FYWGT.sum()), 3),
    "band_k_130_to_200": int(df.in_band.sum()),
    "in_band_flips": int(df.flip.sum()),
    "in_band_flips_pct_unweighted": round(100 * float(df.flip.mean()), 3),
    "in_band_flips_FYWGT": round(float(df.loc[df.flip, "FYWGT"].sum()), 2),
    "in_band_flips_FYWGT_pct": round(100 * float(df.loc[df.flip, "FYWGT"].sum() / df.FYWGT.sum()), 3),
    "outside_uniform_200pct_band": int((df.bbce_fail_all & ~df.in_band).sum()),
    "flip_by_CAT_ELIG": {str(k): int(v) for k, v in df.loc[df.flip, "CAT_ELIG"].value_counts().sort_index().items()},
    "flip_by_FSELDER": {str(k): int(v) for k, v in df.loc[df.flip, "FSELDER"].value_counts().sort_index().items()},
    "conservative_CAT_ELIG2_only_flips": int(df.flip_cat2_only.sum()),
    "conservative_CAT_ELIG2_only_FYWGT": round(float(df.loc[df.flip_cat2_only, "FYWGT"].sum()), 2),
    "conservative_CAT_ELIG2_only_FYWGT_pct": round(100 * float(df.loc[df.flip_cat2_only, "FYWGT"].sum() / df.FYWGT.sum()), 3),
}

rows = []
for (state, size), x in df.groupby(["STATENAME", "FSUSIZE"]):
    rows.append({
        "state": state, "size": int(size), "n": int(len(x)),
        "k": int(x.in_band.sum()),
        "flips": int(x.flip.sum()),
        "flips_FYWGT": round(float(x.loc[x.flip, "FYWGT"].sum()), 2),
        "FYWGT_sum": round(float(x.FYWGT.sum()), 2),
    })
scopes = pd.DataFrame(rows).sort_values(["size", "state"]).reset_index(drop=True)
scopes["flip_pct"] = (100 * scopes["flips"] / scopes["n"]).round(2)
scopes["flip_pct_FYWGT"] = (100 * scopes["flips_FYWGT"] / scopes["FYWGT_sum"]).round(2)

scope_summary = {
    "n_scopes": int(len(scopes)),
    "k0_scopes": int((scopes.k == 0).sum()),
    "flip0_scopes": int((scopes.flips == 0).sum()),
    "k0_pct": round(100 * float((scopes.k == 0).mean()), 2),
    "flip0_pct": round(100 * float((scopes.flips == 0).mean()), 2),
    "scopes_with_flips": int((scopes.flips > 0).sum()),
    "median_n_scopes_with_flips": float(scopes.loc[scopes.flips > 0, "n"].median()),
    "median_flip_pct_scopes_with_flips": round(float(scopes.loc[scopes.flips > 0, "flip_pct"].median()), 2),
    "by_min_n": {},
}
for th in [0, 30, 50, 100, 200, 400]:
    s = scopes[scopes.n >= th]
    scope_summary["by_min_n"][str(th)] = {
        "scopes": int(len(s)),
        "k0": int((s.k == 0).sum()),
        "k0_pct": round(100 * float((s.k == 0).mean()), 2),
        "flip0": int((s.flips == 0).sum()),
        "flip0_pct": round(100 * float((s.flips == 0).mean()), 2),
        "median_n": float(s.n.median()),
        "median_flips": float(s.flips.median()),
    }

rng = np.random.default_rng(20261230)
va = df[(df.STATENAME == "Virginia") & (df.FSUSIZE == 1)].reset_index(drop=True)
cell_a = va.iloc[np.sort(rng.choice(len(va), 401, replace=False))].reset_index(drop=True)
rng = np.random.default_rng(20261230)
s2 = df[df.FSUSIZE == 2].reset_index(drop=True)
cell_b = s2.iloc[np.sort(rng.choice(len(s2), 6969, replace=False))].reset_index(drop=True)


def summarize(name, x, role, source, source_n, sampling):
    return {
        "cell": name, "role": role, "source_scope": source, "source_n": int(source_n),
        "sampling": sampling, "n": int(len(x)),
        "k_band": int(x.in_band.sum()),
        "flips": int(x.flip.sum()),
        "flip_pct_unweighted": round(100 * float(x.flip.mean()), 2),
        "flips_FYWGT": round(float(x.loc[x.flip, "FYWGT"].sum()), 2),
        "FYWGT_sum": round(float(x.FYWGT.sum()), 2),
        "flip_pct_FYWGT": round(100 * float(x.loc[x.flip, "FYWGT"].sum() / x.FYWGT.sum()), 2),
        "empty_band_k0": int(x.in_band.sum() == 0),
        "flip0": int(x.flip.sum() == 0),
        "baseline_fail_gross_130": int((x.FSGRTEST == 0).sum()),
        "conservative_CAT_ELIG2_only_flips": int(x.flip_cat2_only.sum()),
        "conservative_CAT_ELIG2_only_FYWGT": round(float(x.loc[x.flip_cat2_only, "FYWGT"].sum()), 2),
    }


cells = {
    "natural_va_405": summarize("va_405_natural", va, "main natural scope nearest 401", "Virginia x FSUSIZE=1", len(va), "full scope"),
    "natural_size2_7078": summarize("size2_7078_natural", s2, "main natural scope nearest 6,969", "FSUSIZE=2 all 53 jurisdictions", len(s2), "full scope"),
    "exact_401_robustness": summarize("snap_401_exact", cell_a, "row-count-matched robustness", "Virginia x FSUSIZE=1 (n=405)", len(va), "numpy default_rng(20261230) choice without replacement n=401"),
    "exact_6969_robustness": summarize("snap_6969_exact", cell_b, "row-count-matched robustness", "FSUSIZE=2 (n=7,078)", len(s2), "numpy default_rng(20261230) choice without replacement n=6,969"),
}

out = {
    "data_path": str(DATA),
    "rule": {
        "counterfactual": "state withdraws BBCE; gross limit returns from uniform 200% FPL cap to Federal 130% FPL gross screen",
        "baseline_verdict": "active SNAP unit eligible (categorical/BBCE support among supports)",
        "post_edit_verdict": "ineligible if FSGRTEST==0 and PURE_PA==0; otherwise eligible",
        "band": "(GROSSCRN, 2*NETSCRN]",
        "flip_set": "in band AND FSGRTEST==0 AND PURE_PA==0 AND CAT_ELIG in {1,2,3}",
        "caveat": "counterfactual active-case workload; not an observed administrative panel; 200% uniform cap used; 334 BBCE-exit candidates above the uniform 200% band are counted separately in bbce_exit_candidates_all",
    },
    "field_checks": field_checks,
    "global_counts": global_counts,
    "scope_summary": scope_summary,
    "cells": cells,
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
scopes.to_csv(OUT.with_name("snapqc_pilot_bbce_scopes.csv"), index=False, encoding="utf-8-sig")
print(json.dumps(out, ensure_ascii=False, indent=2))
