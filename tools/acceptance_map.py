#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One sheet for a third-party acceptance check.

The review asked for what a `reproduce.py` cannot give by itself: for each main
table and figure of the paper, the input it reads (with the SHA-256 of the file
as it sits in this tree), the command that produces it, and the output file.
That is this document.  It is generated, not typed, so the checksums cannot
drift from the files they name: regenerate after any re-run with

    python tools/acceptance_map.py

Grades are the paper's own (Sect. II-A): *measured on the task*, *measured off
the task* (bare layout / bare kernel), *ledger*, or *corpus* (needs a file that
is downloaded and checked, not redistributed).

A file listed as an input but produced by this tree (e.g. a stored record) is
the version that the paper's numbers were read from; where a script re-times
rather than reads, the row says so.
"""
import hashlib
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "docs", "acceptance-map.md")

# --------------------------------------------------------------------------
# (item, grade, inputs, commands, outputs, check, note)
# inputs / outputs: repo-relative paths  OR  "external: <what and where>"
ROWS = [
    ("Table 1 - whole-table baselines and the one-time build (Sect. 6.1, 6.4)",
     "measured on the task and off the task; build is one-time and outside every per-correction clock",
     ["exp/index_build_cost.py", "exp/out/index_build_cost.json",
      "exp/out/e2e_breakeven.json"],
     ["python exp/index_build_cost.py   # needs PVL_DB, the 3,253,957-row store; 4 prefixes x 3 reps"],
     ["exp/out/index_build_cost.json"],
     "assert: 0.40/1.55/4.44/5.02 s medians; sum T_R 0.307 s over 13,800 decisions; ratios 16.3x and 317x",
     "Build cost is measured on the third host's SQLite; replay sum T_R is read from the 23 stored logs, so the ratio is cross-host."),

    ("Appendix Table A18 - the system matrix (Sect. 2.3)",
     "ledger: no cell is a prediction",
     ["exp/ivm_h2h/ivm_h2h.json", "exp/path_r_h2h/path_r_h2h.json",
      "exp/out/sql_same_instance.json", "exp/out/brin_same_instance.json",
      "exp/out/masked_pipeline.json"],
     ["python exp/sql_same_instance.py", "python exp/brin_same_instance.py"],
     ["exp/out/sql_same_instance.json", "exp/out/brin_same_instance.json"],
     "record (records printed, not asserted)",
     "The ledger names systems and instances.  The measured rows behind it live in the five records listed; PostgreSQL and DuckDB rows need those engines."),

    ("Table 2 - end to end, the 600-correction replay (Sect. 6.1)",
     "measured on the task; the routed row is that archive's selector, not eq. (9)",
     ["exp/prototype/w12/w12_results.json", "exp/out/tab2_rerun.json",
      "exp/out/tab2_main.json"],
     ["python exp/tab2_main.py",
      "python exp/e2e_repro.py      # re-runs the shipped tree: 42,111 flips, this host's clock"],
     ["exp/out/tab2_main.json", "exp/out/tab2_rerun.json"],
     "assert: exp/out/tab2_main.json, exp/out/tab2_rerun.json",
     "p50 columns (23.6 / 28.7 / 27.0 / 7,260 us) are the archive's, box 1, 996,298 lines; the flip count printed is the re-run's (42,111; the archive recorded 42,116)."),

    ("Table 3 - one instance, four arms (Sect. 6.2)",
     "measured on the task",
     ["exp/ivm_h2h/raw_run1.json", "exp/ivm_h2h/raw_run2.json",
      "exp/ivm_h2h/raw_run3.json", "exp/ivm_h2h/ivm_h2h.json",
      "exp/path_r_h2h/path_r_h2h.json"],
     ["cd exp/ivm_h2h && cargo run --release   # 150 corrections x 3 runs, differential dataflow, one worker",
      "python exp/ivm_h2h/aggregate.py",
      "cd exp/path_r_h2h && python path_r_h2h.py   # the Rust harness, same instance"],
     ["exp/ivm_h2h/ivm_h2h.json", "exp/path_r_h2h/path_r_h2h.json"],
     "record (needs a Rust toolchain for the re-run; the stored records are shipped)",
     "Path R 9.5 us, band 13.7 us, IVM 137.2 us (deliver) and 153.4 us (certify) on the 436-row scope."),

    ("Artifact Table A13 - real correction streams, two families (App. A)",
     "corpus: 27 CMS releases, not redistributed (CPT content)",
     ["external: the 27 files listed in data/manifest.json, each with url, bytes and sha256 (CMS.gov; ~250 MB)",
      "data/manifest.json",
      "exp/degree.json", "exp/delta.json", "exp/cheap.json",
      "exp/regime_bc.json", "exp/realband.json"],
     ["python data/fetch.py         # downloads and verifies every sha256 in data/manifest.json",
      "python exp/degree.py", "python exp/delta.py", "python exp/cheap.py",
      "python exp/regime_bc.py", "python exp/realband.py"],
     ["exp/degree.json", "exp/delta.json", "exp/cheap.json", "exp/regime_bc.json", "exp/realband.json"],
     "assert for degree / delta / cheap / regime_bc; daggers (corpus) for realband",
     "`data/manifest.json` is the version pin: file, url, bytes, sha256 of each release. Literature counts on the fetched files re-derive under `python reproduce.py`."),

    ("Appendix Table A21 - the two calibration tuples (Sect. 6.4)",
     "measured on the task; two protocols, never mixed",
     ["exp/out/alt600.json", "exp/out/tuples.json", "exp/kappa_runs.json"],
     ["python exp/alt600.py        # reduces the 30 stored per-process run records; re-times nothing",
      "python exp/fit_kappa_runs.py"],
     ["exp/out/alt600.json", "exp/out/tuples.json", "exp/kappa_runs.json"],
     "assert: exp/out/alt600.json, exp/out/tuples.json",
     "Recorded scan-first: 14.8 / 19.9 us, 11.3 / 25.6 ns -> kappa 0.441, dp 199. Order-controlled: 12.17 / 16.52 us, 7.31 / 34.11 ns -> kappa 0.214, dp 127."),

    ("Artifact Table A4 - six bare layouts and the criterion (App. A)",
     "measured off the task: bare layouts, verification only",
     ["exp/n0_holdout/n0_holdout.json", "exp/n0_holdout/n0_holdout_summary.json",
      "exp/out/tuples.json"],
     ["python exp/n0_holdout/analyze.py     # reduces the stored run; no timing",
      "python exp/n0_holdout/n0_holdout.py  # re-times all six layouts, needs a JDK, ~90 s"],
     ["exp/n0_holdout/n0_holdout_summary.json"],
     "assert: exp/n0_holdout/n0_holdout_summary.json",
     "kappa spans 0.030 to 1.723 across the six layouts; the CERTIS row is Table 6's order-controlled tuple (0.214)."),

    ("Fig. 1 - the decision map on held-out instances (Sect. I)",
     "measured off the task; counts only, no timing",
     ["exp/n0_holdout/n0_holdout.json", "exp/out/decision_map.json",
      "exp/out/figs/fig_decision.pdf"],
     ["python exp/fig_decision.py"],
     ["exp/out/decision_map.json", "exp/out/figs/fig_decision.pdf", "exp/out/figs/fig_decision.png"],
     "derived: counts of tB(k) < tR(n) against k + dp < kappa n in the stored run",
     "2,940 (n, k) cells; 2,623 right (89.2%), 317 wrong; the wrong cells add 22.8 ms, 3.7% of the summed scope-recompute time (617.0 ms)."),

    ("Artifact (not printed) - the density grid and the store-size confound",
     "measured on the task, left; the confound, right",
     ["exp/out/same_store.json", "exp/out/store_size.json",
      "exp/out/figs/fig_grid.pdf"],
     ["python exp/same_store.py --reps 11     # 70 cells in one store of 6,356,470 rows",
      "python exp/store_size.py                 # one cell, store 0.4M -> 6.6M lines",
      "python exp/fig_grid.py"],
     ["exp/out/same_store.json", "exp/out/store_size.json", "exp/out/figs/fig_grid.pdf"],
     "record (re-times)",
     "The band stops paying at density 0.02 / 0.14 / 0.09 for n = 2e4 / 1.5e5 / 4.1e5 rows, inside one store."),

    ("Sect. 6.5 - the empty-band certificate on published aggregates",
     "corpus: CY2024 physician-and-other-practitioners utilisation release, ~10 GB, not redistributed",
     ["external: CMS CY2024 PUF utilisation aggregate (9.78e6 rows), the release pinned as r9 in the paper",
      "exp/utilization.json", "exp/empty_cases.csv", "exp/out/units_bound.json"],
     ["python exp/utilization.py    # needs the 10 GB release pointed at by the environment",
      "python exp/empty_cases.py",
      "python exp/units_bound.py    # corpus-free: reads the stored realband.json aggregates"],
     ["exp/utilization.json", "exp/empty_cases.csv", "exp/out/units_bound.json"],
     "record (utilization), assert (units_bound)",
     "13 of 98 upward moves certified empty on every observed group (codes 21085, G0465, 0562T); 10 of 426 ceiling tests pass, 416 inconclusive, 0 refused."),

    ("Sect. 6.6 - end-to-end break-even",
     "measured on the task; re-times; one seeded store, nothing external",
     ["exp/e2e_breakeven.py", "exp/masked_pipeline.py", "certis.py",
      "exp/out/e2e_breakeven.json", "exp/out/e2e_breakeven_p1.json",
      "exp/out/e2e_breakeven_p2.json", "exp/out/e2e_breakeven_p3.json"],
     ["python exp/e2e_breakeven.py all --processes 3 --reps 60 --stage-reps 40",
      "python tests/test_cross_batch.py"],
     ["exp/out/e2e_breakeven.json", "exp/out/cross_batch.json"],
     "record (timings); assert (exp/out/cross_batch.json: passed 5, total 5)",
     "28 cells = 4 scopes x empty / masked / flip / mixed x sparse / dense, in one store of 3,253,957 rows built in-process (seed 31337); 4 arms + 4 stage clocks; one value edit rekeyed on both layouts; one-code index build. Bytes per cell, the ratio and its paired-bootstrap CI, the oracle regret, and closure (T_R vs R_ve + MAINT, T_B vs Q + B_ve + MAINT) are in the JSON."),
    ("Appendix Table A19 - bounds and the second microarchitecture (Sect. 2.3)",
     "ledger: one bound, one denominator, one repeat microarchitecture; no cell is a system result",
     ["exp/ivm_h2h/raw_run1.json", "exp/ivm_h2h/raw_run2.json",
      "exp/ivm_h2h/raw_run3.json", "exp/ivm_h2h/ivm_h2h.json",
      "exp/path_r_h2h/path_r_h2h.json"],
     ["cd exp/ivm_h2h && cargo run --release   # 3 runs of 150 corrections, one worker",
      "python exp/ivm_h2h/aggregate.py",
      "cd exp/path_r_h2h && python path_r_h2h.py"],
     ["exp/ivm_h2h/ivm_h2h.json", "exp/path_r_h2h/path_r_h2h.json"],
     "record (shipped); needs a Rust toolchain to re-time",
     "The oracle row is the headroom bound of a candidate index, not a system; the second microarchitecture is the three-run repeat on both machines behind the direction reported in Table 6."),

    ("Appendix Table A20 - notation (Sect. 2)",
     "ledger: no measured value in the table",
     [],
     ["(none: the table is notation only; every symbol is defined at first use in the text)"],
     [],
     "no number to reproduce; the symbols match the definitions in Sects. 3 and 4",
     "Printed in Sect. 2 so that one page can be read as a single worked example in Sect. 6.4."),

    ("Artifact Table A14 - the tail of the decision distribution (Sect. 6.4)",
     "measured on the task, derived from the 23 stored process logs",
     ["exp/out/p2_r6_tail.json", "exp/out/paper_tables.json"],
     ["python exp/p2_r6_tail.py      # reads the stored 23 logs; no timing",
      "python exp/reconcile_tables.py  # survives only if Tables 7, 9 and A14 match the printed PDF"],
     ["exp/out/p2_r6_tail.json", "exp/out/paper_tables.json"],
     "assert: python exp/reconcile_tables.py exits 0 on the r73 PDF",
     "Buckets of T_B - T_R over all 600 x 23 decisions; the last bucket and the 1,005-2,000 bucket are the two rows quoted in Sect. 6.4 and in the minor m5 sentence."),

    ("Table 4 - SNAP QC FY2024, second public rule workload (Sect. 6.3)",
     "external public-use records: USDA FNS SNAP Quality Control FY2024 public-use CSV, not redistributed",
     ["external:https://www.fna.usda.gov/ (SNAP QC public-use FY2024 CSV, qc_pub_fy2024.csv)",
      "exp/snapqc_pilot_bbce.py"],
     ["python exp/snapqc_pilot_bbce.py <qc_pub_fy2024.csv>  # writes exp/out/snapqc_pilot_bbce_results.json and scopes CSV"],
     ["exp/out/snapqc_pilot_bbce_results.json", "exp/out/snapqc_pilot_bbce_scopes.csv"],
     "assert: results global_counts n 44891, band_k_130_to_200 4020, in_band_flips 1693, in_band_flips_FYWGT_pct 4.12, conservative_CAT_ELIG2_only_flips 1451 (3.496% FYWGT), outside_uniform_200pct_band 334; scope_summary n_scopes 490, by_min_n['50'] k0 15 of 189",
     "Frozen setting: natural state x size scopes, uniform 200% FPL cap (GROSSCRN, 2*NETSCRN], federal 130% screen after BBCE withdrawal, CAT_ELIG in {1,2,3} main and CAT_ELIG=2-only lower bound. Deterministic row-count-matched 401/6,969 subsamples match the 405-row Virginia x size-1 scope and 7,078-row size-2 scope; the table prints the natural scopes and puts the subsamples in the caption."),

    ("Table 5 - baselines: always-R, always-B, cutoff 0.25, criterion (Sect. 6.4)",
     "measured on the task, derived from the same 23 stored logs",
     ["exp/out/paper_tables.json", "exp/out/heldout_cms.json", "exp/out/table7_ci.json"],
     ["python exp/reconcile_tables.py",
      "python exp/heldout_cms.py      # re-reduces the held-out quarter from the stored logs",
      "python exp/table7_ci.py        # 95% process bootstrap over the 23 LOO processes, 2,000 resamples"],
     ["exp/out/paper_tables.json", "exp/out/heldout_cms.json", "exp/out/table7_ci.json"],
     "assert: reconcile_tables.py; the three baselines are fixed before the later quarter is read",
     "Calibration quarter, later (held-out) quarter and the 23-process leave-one-out are the three column blocks; medians of three replays and the pooled value are both printed in the caption. Since r77 the leave-one-out block prints 95% process-bootstrap brackets (exp/table7_ci.py) and Sect. 6.4 gives the paired cell-bootstrap interval of the held-out difference (same file). Since r90 the caption states that table cells are pooled, the parenthetical calibration/held-out accuracy is the median of three replays, and the bottom delta row is net time vs always-R (not accuracy)."),

    ("Appendix Table A24 - 25 external scopes, 4 DME and 21 SDUD (Sect. 6.5)",
     "corpus: CMS Medicare DME (A4238, A6533) and Medicaid SDUD NDC files, not redistributed; each scope carries its URL and sha256 in exp/out/m6_ndc_ledger.json",
     ["exp/out/m6_scopes.json", "exp/out/m6_ndc_ledger.json",
      "exp/out/e1_sdud_expanded.json", "exp/out/e1_dme_A4238.json",
      "exp/out/e1_dme_boundary.json"],
     ["python exp/m6_scopes.py       # relative paths; writes exp/out/m6_scopes.json",
      "python exp/m6_ndc_ledger.py",
      "python exp/reconcile_tables.py"],
     ["exp/out/m6_scopes.json", "exp/out/m6_ndc_ledger.json"],
     "assert: exp/out/m6_scopes.json summary (20 scored: criterion 18/20 and cutoff 18/20; raw all-scope counters 20/25 and 21/25 include ambiguous cells; fit column in_fit/n_in_fit = 15, fresh block 12/12) and reconcile_tables.py exit 0",
     "The 12 fresh scopes (three NDCs x four shapes) were added in the r71 expansion; they live in the fresh block of the same JSON, so the printed 18/20, 1.29%, and the interval bounds all come from one file. Since r76 each scope also carries `fit_sets` and `in_fit` (DME programme refit / path-B dev set), the fit column of Appendix Table A24."),

    ("Table 6 - the six scalars at 412,875 rows (Sect. 6.6)",
     "measured on the task; the second host T9 and the repeat host R-host",
     ["exp/out/e2e_breakeven.json", "exp/out/e2e_breakeven_p1.json",
      "exp/out/e2e_breakeven_p2.json", "exp/out/e2e_breakeven_p3.json",
      "exp/e2e_breakeven.py", "exp/table5_cluster.py"],
     ["python exp/e2e_breakeven.py all --processes 3 --reps 60 --stage-reps 40",
      "python exp/table5_cluster.py   # process-cluster t intervals over the 3 per-process medians"],
     ["exp/out/e2e_breakeven.json", "exp/out/table5_cluster.json"],
     "record (re-times); assert (exp/out/table5_cluster.json: six point ratios 0.514/0.525/0.598/0.800/0.861/0.923; all six t-CI upper bounds below 1, max 0.925766; max process-median range 0.0227)",
     "Every cell is one ratio of the store-wide scan on the named host; the caption names T9 and R-host, states cluster=process with 60 reps within process, and prints the 95% t interval over the three process medians. The repeat host has five processes and is shown as direction only."),

    ("Section 6.6 - Q_R discovery sensitivity (401 and 6,969 rows)",
     "derived from the stored T9 replay cells; no new timing",
     ["exp/out/e2e_breakeven.json", "exp/qr_sensitivity.py"],
     ["python exp/qr_sensitivity.py   # paired median T_B - T_R(0) thresholds"],
     ["exp/out/qr_sensitivity.json"],
     "assert: 401-row thresholds 2.479-2.749 us; dense 6,969-row thresholds 8.457-19.524 us; six 6,969-row cells (three sparse already at Q_R=0) and six 401-row cells are band-favored at Q_R=1,500 and 2,000 us",
     "Q_R is added to path R only; the T9 band path is held fixed. The engine's 1,566 vs 1,018 us discovery costs are the motivating scale, not an input to the replay sensitivity."),

    ("Table 7 - instrument x crossing and engine leave-one-out (Sect. 6.6)",
     "measured on the task; replay T9 paired medians (Table A1), engine p50 B/R (Tables A1 and A17); no new timing",
     ["exp/out/e2e_breakeven.json", "exp/out/sqlite_obligation.json",
      "exp/out/sqlite_durability.json", "exp/out/pg_obligation.json",
      "exp/engine_loo.py", "exp/out/engine_loo.json",
      "exp/engine_cutoff_agreement.py", "exp/out/engine_cutoff.json"],
     ["python exp/e2e_breakeven.py all --processes 3 --reps 60 --stage-reps 40",
      "python exp/sqlite_obligation.py all --processes 3 --reps 30",
      "python exp/sqlite_durability.py --processes 3 --reps 30",
      "python exp/pg_obligation.py all --processes 3 --reps 30",
      "python exp/engine_loo.py      # leave-one-cell-out over the 12 cells per engine",
      "python exp/engine_cutoff_agreement.py   # free cutoff 0.25: band iff k/n < 0.25"],
     ["exp/out/e2e_breakeven.json", "exp/out/sqlite_obligation.json",
      "exp/out/sqlite_durability.json", "exp/out/pg_obligation.json",
      "exp/out/engine_loo.json", "exp/out/engine_cutoff.json"],
     "assert: replay paired medians 1.227 / 1.120 / 1.152; SQLite off p50 0.536 / 0.799 / 0.508; SQLite on p50 0.962 / 0.972 / 0.958; PostgreSQL off p50 0.669 / 0.825 / 0.559; frozen 6/12 each; cutoff 0.25 8/12 each (p50, durability off); LOO 4/12 SQLite, 6/12 PostgreSQL",
     "Replay column read from e2e_breakeven.json (paired median TB/TR as in Table A1); engine columns read from the rows_data ratio_p50 fields (the same p50 B/R statistic as Table A17). The leave-one-cell-out columns are exp/out/engine_loo.json: 4/12 SQLite and 6/12 PostgreSQL, both at or below 6/12. The free cutoff 0.25 agreement is exp/out/engine_cutoff.json (band iff k/n < 0.25; 8/12 per engine, same verdicts under p50 and paired median)."),

    ("Fig. 2 - the five stages of one correction (Sect. 5)",
     "schematic: the stages of the shipped prototype, no measured number in the figure",
     ["exp/masked_pipeline.py", "exp/out/masked_pipeline.json"],
     ["(no data command: the figure is drawn from the prototype's own pipeline; the timings of the stages are Table 2)"],
     ["exp/out/masked_pipeline.json"],
     "schematic; the timings of the stages are in Table 2 and the masked_pipeline.json record",
     "Placed in Sect. 5 so the reader can see where the certificate is issued; it prints no number."),

    ("Table A16 - the 480-cell calibration grid behind the cutoff s = 0.25 (Sect. 6.4, Appendix Sect. A.17)",
     "derived from the stored fit instance F; no timing",
     ["exp/n0_holdout/n0_holdout.json", "exp/table480_cutoff.py"],
     ["python exp/table480_cutoff.py    # writes exp/out/grid480.json"],
     ["exp/out/grid480.json"],
     "assert: grid480.json n_cells 480, band_wins 374, accuracy_at_0p25 91.25, best_ratio 0.25",
     "8 fit n-levels x 10 fit k-levels x 6 bare layouts; the tied ratio at k/n = 0.25 is counted on the band side (the sweep in exp/n0_holdout/analyze.py::selectivity); strict k/n < 0.25 scores 89.17% on the same grid."),
]


def sig(rel):
    """SHA-256 and size of a shipped file, or None when it is not in the tree."""
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return None
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest(), os.path.getsize(p)


def cell(rel):
    if rel.startswith("external:"):
        return rel
    s = sig(rel)
    if s is None:
        return "MISSING  %s" % rel
    return "`%s`  sha256 `%s`  %s B" % (rel, s[0], format(s[1], ","))


def main():
    lines = []
    lines.append("# Acceptance map: paper item -> input -> command -> output")
    lines.append("")
    lines.append("Generated by `python tools/acceptance_map.py` from this tree; regenerate after any")
    lines.append("re-run.  Every checksum is the SHA-256 of the file as it sits in the release, so a")
    lines.append("reader can compare it with `sha256sum` without running anything.  Grades follow the")
    lines.append("paper's Sect. II-A (measured on the task / off the task / ledger / corpus).")
    lines.append("")
    lines.append("The whole tree in one command: `make verify` (= `python tools/audit.py` +")
    lines.append("`python reproduce.py --no-data`).  A file that is listed as an input and produced by")
    lines.append("this tree is the stored version the paper's numbers were read from.")
    lines.append("")
    missing = 0
    for item, grade, ins, cmds, outs, check, note in ROWS:
        lines.append("## " + item)
        lines.append("")
        lines.append("**Grade.** " + grade)
        lines.append("")
        lines.append("**Input**")
        lines.append("")
        for x in ins:
            lines.append("- " + cell(x))
            if x.startswith("external:") or sig(x) is None:
                missing += int(not x.startswith("external:"))
        lines.append("")
        lines.append("**Command**")
        lines.append("")
        lines.append("```")
        for c in cmds:
            lines.append(c)
        lines.append("```")
        lines.append("")
        lines.append("**Output**")
        lines.append("")
        for x in outs:
            lines.append("- " + cell(x))
            missing += int(sig(x) is None)
        lines.append("")
        lines.append("**Check.** " + check)
        lines.append("")
        lines.append(note)
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("Files named above and not present in this tree: %d." % missing)
    lines.append("")
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print("wrote %s: %d items, %d missing files" %
          (os.path.relpath(OUT, ROOT).replace(os.sep, "/"), len(ROWS), missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())