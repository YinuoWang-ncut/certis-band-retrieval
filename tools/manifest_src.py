"""Write tools/manifest.tsv, asserting it covers the tree exactly.

Run once from the release root; the result is committed and from then on the
manifest is the source of truth and `tools/audit.py` checks it against disk.
Generating rather than hand-typing is deliberate: a 55-row table typed by hand
is a 55-row table with a missing row.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import audit  # noqa: E402

E, C, P, L, H = "entry", "corpus", "provenance", "legacy", "helper"

ROWS = {
    # ---- on the entry point, no corpus -----------------------------------
    "tests/test_theorems.py":
        (E, "eleven theorem witnesses; run first, and a failure stops the run"),
    "tests/test_cap_endpoint.py":
        (E, "cap endpoints: units at C and C+1, both paths, plus the theta=C counterfactual"),
    "tests/test_cross_batch.py":
        (E, "cross-batch support state: X1a/X1b two batches in a row, X2 in-batch cancel, X3 endpoints, X4 effective range"),
    "exp/e2e_breakeven.py":
        (E, "end-to-end break-even: R / fixed B / probe-first / veto-first and four stage clocks on 28 cells, one value edit rekeyed on both layouts"),
    "exp/boundary.py":
        (E, "kappa and n_0 for the two accounts; asserted against boundary.json"),
    "exp/alt600.py":
        (E, "the 600-correction replay under both protocols; asserted, not re-timed"),
    "exp/grid80.py":
        (E, "the 80-cell calibration grid; its stored run is asserted"),
    "exp/store_size.py":
        (E, "one cell held fixed while the store grows; the |D| confound"),
    "exp/masked_pipeline.py":
        (E, "the pipeline at the four published scopes under eight builds"),
    "exp/build_triple.py":
        (E, "bare kernels on that same store, under both compactions and gathers"),
    "exp/prim_cost.py":
        (E, "the two primitives and their crossover, on a synthetic array"),
    "exp/fig_ratio.py":
        (E, "Fig. 2: the ratio against scope, with paired bootstrap intervals"),
    "exp/layout_sensitivity.py":
        (E, "six value/id width pairs, standing in for a third machine"),
    "exp/sql_same_instance.py":
        (E, "DuckDB and SQLite on one instance, to price the candidate list"),
    "exp/sigma_selfpay.py":
        (E, "Prop. 4 measured in nesting order: mask, then update, then both"),
    "exp/n0_holdout/analyze.py":
        (E, "reduces the six-layout stores to Table VI; reads, does not re-time"),
    "exp/n0_robust/probe_rows.py":
        (E, "the rank probe re-expressed in the units of eq. (6)"),
    "exp/n0_impl/dline.py":
        (E, "solves eq. (6) for the decision term on the V-E table"),
    "exp/scope_calculator.py":
        (E, "the criterion as a calculator: counts in, the arm and the floor out"),
    "exp/policy600.py":
        (E, "the three routing policies over the 600 corrections, composed from recorded arms; asserted"),
    "exp/tab2_main.py":
        (E, "Table 2 end-to-end: reads exp/prototype/w12 record, asserts 7260/28.7/23.6/27.0, archive 42,116 and printed 42,111"),
    "exp/tab2_rerun.py":
        (P, "re-measures the Table 2 cell on the reader's machine (counts host-free, timings not); writes exp/out/tab2_rerun.json"),
    "exp/brin_same_instance.py":
        (P, "the BRIN arm of Sect. 6.2; needs a local PostgreSQL 16 and the reader's own claim CSV"),
    "exp/synth_e2e.py":
        (E, "five stages on data/synth; every flip checked, no CMS tables"),
    "exp/scope_vs_D.py":
        (E, "Sect. V-A's four scopes at five store sizes; the |D| sensitivity"),
    "exp/fig_grid.py":
        (P, "the two panels of Fig. 1, from the stored records"),
    # ---- on the entry point, corpus-gated (make full) ---------------------
    "exp/degree.py":
        (C, "degree of the real edit set; needs data/mue and data/cms"),
    "exp/regime_bc.py":
        (C, "regimes (b) and (c) on the real threshold distribution; corpus"),
    "exp/delta.py":
        (C, "the published delta and the four things it does not determine"),
    "exp/cheap.py":
        (C, "the two cheaper certification structures, and the 13 of 98"),
    "exp/utilization.py":
        (C, "the CY2024 aggregate behind the emptiness certificate; corpus"),
    "exp/empty_cases.py":
        (C, "one line per certified-empty move; the slack a reader can recount"),
    "exp/closed_loop.py":
        (E, "Sect. VI-F closed loop: one correction sequence of 144 corrections in 12 rounds over 12 codes in one store, four arms, value edits at 0 / 2 / 16 per trace, re-key on the flat sorted index"),
    "exp/sqlite_obligation.py":
        (P, "Table 10: whole obligation on a real SQLite 3.53.1 B-tree, 12 cells x 3 processes x 30 paired reps; stored, needs the generated 3,253,957-row store"),
    "exp/sqlite_durability.py":
        (P, "Table 10 durability-on counterfactual: SQLite journal_mode=DELETE, synchronous=FULL on the two lowest-off-B/R cells (401/mixed, 412,875/masked), 3 processes x 30 paired reps; stored, needs the 3,253,957-row store"),
    "exp/pg_obligation.py":
        (P, "Table 10: whole obligation in PostgreSQL 16.4 on the same 3,253,957-row store, 12 cells x 3 processes x 10 paired reps, synchronous_commit=off; stored, needs the generated store and a PostgreSQL cluster"),
    "exp/e1_dme_boundary.py":
        (P, "Table 9 and Sect. VI-F second-programme timing: DME Supplier Services MUE 4->6 move on three scopes, aggregate-derived claim lines, 3 processes x 60 paired reps; stored, needs the DME releases under CERTIS_DME"),
    "exp/second_generator.py":
        (P, "Table 9 bottom: relative-score second generator timing block on 4 scopes x 3 shapes x 2 densities plus empty cells, 3 processes x 60 paired reps; stored"),
    "exp/second_generator_criterion.py":
        (P, "Eq. (9) hit rate on the relative-score generator: fit on one instance, score 3 held-out instances over 10 n x 12 k = 340 cells; 328 vs 265 for the cutoff; stored"),
    "exp/heldout_cms.py":
        (C, "Sect. VI-F held-out quarter: the frozen order-controlled tuple on 2026 Q3 practitioner PTP plus the 2026 Q1 MUE season; needs those five CMS files under CERTIS_DATA"),
    "exp/certificate_coverage.py":
        (C, "Sect. VI-E certificate coverage over all 29 ever-moving codes and the held-out 2026 Q1 MUE season; needs the CY2024/CY2026 MUE, 2026 Q3 PTP and geo files under CERTIS_DATA"),
    "exp/fm1_heldout_seasons.py":
        (C, "FM-1 expansion of the Sect. VI-E held-out certificate sample to five consecutive quarterly MUE transitions (2025 Q1 to 2026 Q4; 53 upward edits on 53 codes); needs the six MUE releases and CY2024 provider-service CSV under CERTIS_DATA"),
    "exp/fm1_dme_programme.py":
        (C, "second public rule programme in Sect. VI-E: DME Supplier Services MUE (12 quarterly releases, 2024 Q1 to 2026 Q4) and CY2024 DME by Supplier and Service; needs the 12 DME MUE packs and the DME utilisation CSV (or api_cache JSONs) under CERTIS_DATA/dme"),
    # ---- run once, output stored, numbers pinned by expected.json ---------
    "exp/bigscope.py":
        (P, "bare paths at five scope sizes; its stored run is what V-D quotes"),
    "exp/realband.py":
        (P, "the band-density ceiling from published aggregates; stored"),
    "exp/fullpath_band_vs_scan.py":
        (P, "the six-density full-path comparison at 401 rows; stored"),
    "exp/grid_fixedD.py":
        (P, "the 70-cell grid at fixed |D|; supersedes the calibration confound"),
    "exp/same_store.py":
        (E, "the fixed-|D| grid: 70 cells in one store; its stored run is asserted"),
    "exp/certificate_reach.py":
        (P, "how far the emptiness certificate reaches, and the S/B correlation"),
    "exp/corpus_point.py":
        (P, "n = 394 and k = 182 computed rather than asserted, from the corpus"),
    "exp/cost_model.py":
        (P, "one accounting for both paths; superseded in the paper by eq. (11)"),
    "exp/cross_machine.py":
        (P, "the second box; needs a second machine, so stored not re-run"),
    "exp/e2e_repro.py":
        (P, "whether the end-to-end pipeline is runnable today; a one-off probe"),
    "exp/fit_kappa_runs.py":
        (P, "turns the seven duel runs into the recorded kappa interval"),
    "exp/ivm.py":
        (P, "the IVM baseline; needs differential dataflow, so stored"),
    "exp/ivm_h2h/mkdata.py":
        (P, "dumps the instance for the Rust harness; a build step, not a run"),
    "exp/ivm_h2h/aggregate.py":
        (P, "folds three harness runs into the table the paper prints"),
    "exp/n0_holdout/n0_holdout.py":
        (P, "out-of-grid holdout for the cost model; needs a JDK, so stored"),
    "exp/n0_impl/scale.py":
        (P, "does the boundary move with |D|; stored, three sizes in one process"),
    "exp/n0_impl/scale_reps.py":
        (P, "fresh-process repetitions of the size sweep; 150 stored runs"),
    "exp/n0_robust/n0_robust.py":
        (P, "n_0 across six backends; needs the JVM and sqlite builds, stored"),
    "exp/n0_robust/fig_n0.py":
        (P, "two panels for the robustness section; reads the stored sweep"),
    "exp/n0_robust/fix_boot.py":
        (P, "re-does one bootstrap with the correct estimator; recorded as a fix"),
    "exp/path_r_h2h/path_r_h2h.py":
        (P, "path R on the instance Table V uses; needs the Rust harness"),
    "exp/rank_probe.py":
        (P, "what it costs to learn k; the source of the rank-probe term"),
    "exp/run_duel_big.py":
        (P, "the duel at larger N, seven runs; stored under exp/duel_big"),
    "exp/run_duel_repeat.py":
        (P, "the duel re-measured with repeated sweeps; the data behind kappa"),
    "exp/veto_duel_rot.py":
        (P, "the duel with arm order rotated inside each correction; 9 runs"),
    "exp/synpuf_gate.py":
        (P, "the DE-SynPUF feasibility gate; it killed that branch, and it is why"),
    "exp/third_host.py":
        (P, "the third host (two-vCPU Linux cloud guest); run there, records stored, refit here"),
    "exp/ellipse.py":
        (P, "the box of marginal ranges against the 95% ellipse: the two (kappa, dp) records, no timing"),
    "exp/r46_analyses.py":
        (P, "r46 derived summaries: cross-implementation transfer matrix, McNemar comparison, obligation exits, robustness"),
    "exp/fig_decision.py":
        (P, "the decision map (Fig. 1): 2,940 held-out (n, k) cells, measured winner against k + dp < kappa n, counts only"),
    # ---- superseded, kept for the record ---------------------------------
    "exp/bootstrap_kappa.py":
        (L, "superseded as the paper's error bar; the paired interval replaced it"),
    "exp/bootstrap_kappa_check.py":
        (L, "delta-method cross-check of the superseded bootstrap"),
    "exp/grid_calibration.py":
        (L, "the first 80-cell grid, whose stores grew with the scope; superseded"),
    "exp/n0_impl/legacy_withdrawn/scale_16m.py":
        (L, "withdrawn: one repetition of the 16.7M cell, wrong protocol"),
    "exp/n0_impl/legacy_withdrawn/scale_16m_reps.py":
        (L, "withdrawn with scale_16m.py; kept so the withdrawal is auditable"),
    "exp/units_bound.py":
        (E, "line-level band ceiling against the day count; every certificate recomputed"),
    "exp/grid_regret.py":
        (E, "the 24-cell and 70-cell grids scored apart, with regret per cell"),
    "exp/lopo.py":
        (E, "leave-one-process-out over the 23 recorded series; reads, does not re-time"),
    "exp/zero_output.py":
        (E, "empty band against a nonempty fully masked band, one store"),
    "exp/build_amort.py":
        (E, "build time, space per row and the amortisation count"),
    # ---- tooling, not experiments ---------------------------------------
    "tools/audit.py":
        (H, "this ledger: three-way consistency, exits non-zero on a regression"),
    "tools/manifest_src.py":
        (H, "the editable source of manifest.tsv; edit ROWS here and re-run it"),
    "tools/set_url.py":
        (H, "fills the artifact URL into README, CITATION and .zenodo.json"),
    "tools/push.py":
        (H, "upload helper for the release archive; not part of reproduction"),
    "tools/push_api.py":
        (H, "the same upload over HTTP; not part of reproduction"),
    "tools/acceptance_map.py":
        (H, "regenerates docs/acceptance-map.md: paper item -> input (sha256) -> command -> output"),
}

disk = audit.disk_scripts()
have, want = set(disk), set(ROWS)
if have != want:
    print("MISMATCH")
    for s in sorted(have - want):
        print("  on disk, no row:   ", s)
    for s in sorted(want - have):
        print("  row, not on disk:  ", s)
    sys.exit(1)

# the manifest must not contradict reproduce.py
inv = audit.invoked_scripts()
on_entry = {p for p, (st, _) in ROWS.items() if st in ("entry", "corpus")}
if on_entry != inv:
    print("MISMATCH vs reproduce.py")
    for s in sorted(on_entry - inv):
        print("  manifest says on the entry point, never called:", s)
    for s in sorted(inv - on_entry):
        print("  called, manifest does not say so:            ", s)
    sys.exit(1)

lines = ["# path\tstatus\twhy",
         "# status: entry | corpus | provenance | legacy | helper",
         "# entry/corpus must be reachable from reproduce.py; provenance means a",
         "# stored run whose numbers expected.json pins; legacy is superseded.",
         "# prototype/ is excluded: a vendored driver tree, not part of the claim."]
for p in sorted(ROWS):
    st, why = ROWS[p]
    lines.append("%s\t%s\t%s" % (p, st, why))
with io.open(os.path.join(HERE, "manifest.tsv"), "w", encoding="utf-8",
             newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print("wrote tools/manifest.tsv: %d rows (%d entry, %d corpus, %d provenance, "
      "%d legacy, %d helper)"
      % (len(ROWS),
         sum(1 for s, _ in ROWS.values() if s == "entry"),
         sum(1 for s, _ in ROWS.values() if s == "corpus"),
         sum(1 for s, _ in ROWS.values() if s == "provenance"),
         sum(1 for s, _ in ROWS.values() if s == "legacy"),
         sum(1 for s, _ in ROWS.values() if s == "helper")))
