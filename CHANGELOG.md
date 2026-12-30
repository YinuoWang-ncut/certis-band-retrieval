## r93 (2026-12-31) - r92 cold read, FZ-b shared FM-1 and FM-2 (abstract frozen)

* FM-1: all "always-scope remains the stronger default" statements are
  qualified to the replay decision sets (Table 5). The Conclusion now states
  the fitted form is per-element replay only (n >= 594, k + dp < kappa n;
  Table 7), that both engines give the band all 12 cells (8/8 nonempty,
  4/4 zero-candidate, including 401-row cells) and that the boundary is not
  an engine law; on the replay decision sets always-scope is more accurate
  and lower-regret. Sect. 6.6 adds that the 12-cell engine grid is a
  transfer check at p50 with durability off on one store, not a workload
  distribution.
* FM-2: Table 1 caption prints the order-controlled tuple (c_R = 7.3 ns/row,
  c_B = 34.1 ns/candidate, F_R = 12.2 us, F_B = 16.5 us, kappa = 0.214,
  dp = 127; Appendix Table A21) and the row labels 11.3 ns/row as the
  recorded protocol. Sect. 4 Path R uses c_R = 7.3 ns/row (11.3 recorded).
  Table 6 adds pred B/R (0.197 sparse, 1.872 dense) beside meas B/R and
  states the criterion is a sign/winner classifier, not a latency
  predictor. Sect. 6.4 replaces "matches the stopwatch" by sign/winner
  agreement on 89.2% of 2,940 verification-only off-task bare-layout kernel
  cells (sign agreement, not a ratio match) and expands the 401-row worked
  example (predicted 1.68 vs measured 1.23; F_R/c_B = 358 candidates;
  fixed costs negligible at 412,875 rows; slope gap is an out-of-domain
  extrapolation from n <= 65,536, a diagnostic not a routing rule).
* Conclusion qualifies the 89.2% sentence with verification-only, off-task
  bare-layout kernel cells. To hold 13 pages, non-target paragraphs in
  Related Work, Sect. 6.4-6.6 and Sect. 7 were compressed by equivalent
  wording (net -59 words); no new experiment, data, or uncomputed number.
* Artifact code, datasets and Appendix A are unchanged from r92; this
  release adds the r93 record only. Body 13 pages, references p.13,
  Overfull 0, abstract identical to r92.

## r92 (2026-12-30) - r91 cold read, FZ-b shared FM-1 and FM-4 (abstract frozen)

* FM-1: Table 7 adds the free cutoff 0.25 baseline (`band iff k/n < 0.25`; p50,
  durability off): 8/12 cells per engine (SQLite and PostgreSQL), against
  6/12 frozen, 5/12 and 6/12 refits, 4/12 and 6/12 LOO. New
  `exp/engine_cutoff_agreement.py` -> `exp/out/engine_cutoff.json` records
  the per-cell k/n verdicts (SQLite 8/12, PostgreSQL 8/12). Sect. 6.6 and
  Sect. 7 state that no fitted rule exceeds the free cutoff.
* FM-4: the name/term table moves to the opening of Sect. 2 and absorbs the
  process / quarter / path R,B / regret terms; a 401-row, k=17 running
  example threads Sect. 3.3 -> Sect. 6.4, and the 44,606-row second worked
  cell is removed (remaining cells point to Appendix Table A1); Sect. 1 is
  rewritten at lower number density.
* FM-3: Sect. 6.5 reports the three ledgers separately (MUE 13/98, PTP
  20/253, DME 1/32); the pooled 34/383 (8.9%) is marked descriptive with no
  cross-release estimate or interval. Sect. 1 and Conclusion use the
  per-ledger rates.
* FM-2 (appendix): Appendix Table A10 caption replaces the unlabelled
  (0.22-0.66%) with the 95% 60-batch cluster interval [-0.10, 0.94] and
  notes the 23-process cluster over the same decisions gives 0.22-0.64%;
  `docs/appendix-A.pdf` rebuilt at 12 pages, Overfull 0.
* Table numbering unchanged (baselines Table 5, six scalars Table 6,
  instrument Table 7, obligations Table 8). Abstract identical to r91; body
  13 pages, references p.13, Overfull 0.
* Artifact audit closure: `tools/manifest.tsv` now registers every shipped
  script (130 rows, including `exp/engine_cutoff_agreement.py`), and
  `docs/claim-to-code.md` carries rows for `exp/reconcile_tables.py` and
  `exp/heldout_reconcile.py`; `exp/reconcile_tables.py` checks the Appendix
  Table A11 scored-only totals (17 scored: crit 16, cut 17). `tools/audit.py`
  reaches 0 discrepancies and `reproduce.py --no-data` exits 0.

## r91 (2026-12-30) - r90 cold read, P0-1 second public rule workload (abstract frozen)

* New Table 4: USDA FNS SNAP QC FY2024 as a second non-CMS public rule
  workload. 44,891 active cases in 490 natural state x household-size
  scopes; uniform 200% FPL cap band (GROSSCRN, 2*NETSCRN]; counterfactual
  state BBCE withdrawal to the federal 130% gross-income screen. Main flip
  requires FSGRTEST=0, PURE_PA=0, CAT_ELIG in {1,2,3}: 4,020 in-band rows,
  1,693 flips (3.77% unweighted, 4.12% FYWGT); CAT_ELIG=2-only lower bound
  1,451 flips (3.50% FYWGT); 334 above-cap candidates outside the band;
  n>=50 natural scopes: 15/189 empty, 34/189 zero-flip; deterministic
  row-count-matched 401/6,969 subsamples: 8/410 flips (1.78%/6.80% FYWGT).
* Section 3.1 adds the fiscal-year gross-income screen and active-case
  sample month to the time-axes paragraph. Section 6.3 hosts the table.
  Section 7 Scope integrates SNAP QC while retaining the original scope
  facts (the T10 index build point is written as the third host's SQLite
  cross-host comparison); baseline, six-scalar, instrument and obligation
  tables shift to Tables 5-8.
* To hold the 13-page limit, equivalent wording was compressed in Sect. 6.3
  (Families A/B and release-delta paragraphs), Sect. 6.4, Related Work and
  the Conclusion; all numbers and scope facts are retained. SNAP table
  caption is scriptsize so the table and caption fit the column.
* New `exp/snapqc_pilot_bbce.py` -> `exp/out/snapqc_pilot_bbce_results.json`
  and `exp/out/snapqc_pilot_bbce_scopes.csv`; the 92 MB raw FNS CSV is not
  redistributed, and the script accepts its path as argv[1] or SNAPQC_CSV.
* Body 13 pages, references p.13, Overfull 0; abstract unchanged.

## r90 (2026-12-30) - r89 cold read, user-scoped four fixes

* FM-2 (abstract): the 412,875-row sentence is restricted to replay host T9
  and states that a repeat host reverses the three dense cells.
* FM-3 / m2 (Table 5): prints 95% t intervals over the three per-process
  medians (cluster=process, 60 reps within process, df=2); all six upper
  bounds are below 1 (max 0.926) and the max process-median range is 0.023.
  New `exp/table5_cluster.py` -> `exp/out/table5_cluster.json`; Table 5
  caption names the cluster unit and the five-process repeat host as
  direction only.
* FM-4 (Q_R): Eq. (8) adds scope discovery Q_R; the text gives Q_R=0 for
  per-code CSR and the +Q_R/c_B term in the criterion; Table 7 gains the
  discovery row. Section 6.6 reports the 401-row flip thresholds (2.48-2.75
  us), the dense 6,969-row thresholds (8.46-19.52 us), and the 6/6 band side
  at 1.5 ms and 2,000 us. New `exp/qr_sensitivity.py` ->
  `exp/out/qr_sensitivity.json`.
* m3 / m4 (Table 4): cells are stated as pooled, the parenthetical
  calibration/held-out accuracy as the median of three replays, and the
  bottom row is labelled "net time" with its denominator in the caption.
* Body 13 pages, references p.13, Overfull 0. Abstract is no longer frozen:
  it carries the host qualification requested in this round. Appendix
  unchanged (12 pages).

## r89 (2026-12-30) - r88 cold read, FZ-b target (shared FM-1 + FM-2 to zero)

* FM-1 (readability): new Table 7 "who pays for what" (probe, scan/gather,
  mask, write-back/COMMIT, build, re-key; path R vs path B; the three nested
  obligations); Sections 6.1-6.6 each open with a conclusion sentence;
  Section 1.1 is split into a contribution paragraph and a separate
  diagnostic-evidence paragraph; Section 1.2 is split into three
  one-finding paragraphs. Table numbers 1-6 are unchanged.
* FM-2 (contribution positioning): Section 1.1 orders the outputs as
  (i) cost protocol, (ii) empty-band certificate, (iii) criterion as
  diagnostic; Section 9 opens with the three conditions for choosing the
  band (n >= n0, k + dp < kappa n under the host-refitted order-controlled
  tuple, and on the fitted per-element instrument, not inside an engine).
* Folded into the rewritten sentences: Section 1.2(i) now reads "142
  undecided, 68 inside, 2 forced overtake and 137 unobserved (Table A15)";
  Section 1.1 names "the criterion and cutoff 0.25" instead of "the two rules".
* Abstract frozen and byte-identical to r85; body 13 pages, references p.13,
  Overfull 0. Appendix unchanged (12 pages, 0 errors, 0 Overfull).

## r88 (2026-12-30) - r87 FZ-d target (FM-3 + FM-4 + m1-m8 text fixes)

* FM-3: Sections 1.2, 6.4 and 9 attribute the stopwatch agreement to the form
  (9), each object with its own fitted tuple (Table A23); the 2,940-cell fit
  is marked per-layout, verification-only, measured off the task, and n0=594
  is restricted to the CERTIS order-controlled tuple. Section 6.4 title kept.
* FM-4: Table 4 caption states the frozen tuple is the 23-run order-controlled
  record fit on these same 23 workers and 600 calibration corrections, so the
  calibration criterion column is in-sample; held-out is the later quarter;
  LOO refits on the other 22.
* m1: Table 6 SQLite off 401-row B/R 0.51-0.83 -> 0.51-0.80.
* m2: 42,111 shipped flips led in Section 1.2 and Section 6.1, 42,116 kept as
  archived record.
* m3: Table 1 5.8-7.3 -> 5.8-7.4 ns/row.
* m4: 2.6 us probe labeled replay host T9; 3.0 us probe labeled
  order-controlled record.
* m5: n0=594 qualified to the CERTIS order-controlled tuple.
* m6: "three zero-threshold policies" -> "three baseline policies".
* m7: Section 4.4 admission test on cache lines, not on latency.
* m8: Section 6.4 25 external scopes adds the A24 fit:in gloss (DME programme
  refit, not the scored tuple or cutoff).
* Abstract frozen and byte-identical to r85; body 13 pages, references p.13,
  Overfull 0. Appendix unchanged (12 pages, 0 errors, 0 Overfull).

## r87 (2026-12-30) - r86 cold read, FZ-b target (shared FM-1 to zero)

* FM-1: Section 1.1 and Section 9 split the "(Table 4)" anchor: the Table 4
  claim now carries criterion 86.0 vs always-R 91.0 on calibration; the
  2,940-cell comparison is tied to Figure 1 and Appendix A.25.
* FM-2 wording: "statistically indistinguishable" replaced by "not
  statistically distinguishable at this grid size" in Section 1.1, Section 9
  and Section 6.5, with the 6-layout cluster 95% CI -6.7 to +8.7 points and
  the statement that no equivalence margin was pre-specified.
* Not changed this round: FM-3, FM-4, FM-5, m1-m8 (not shared; report says
  they do not block acceptance); abstract frozen and byte-identical to r85.
  Body 13 pages, references start p.13, Overfull 0.

## r86 (2026-12-30) - r85 cold read, Plan B (abstract frozen)

* FM-1: 23 workers replay the same 600 corrections (identical n,k in all 23
  logs); 13,800 decisions are worker-replicated; LOO intervals recomputed by
  60-batch cluster bootstrap (criterion Acc 82.3 [80.0,84.6], dAcc -3.5
  [-5.8,-1.2], dReg +0.42 [-0.10,0.94]); leave-one-worker-out is refit
  stability, out-of-sample via leave-one-batch-out 82.35% [80.0,84.6];
  A9 14.21% reconciled as 485/5,400=9.0% plus 1,476/8,400=17.6%.
* FM-3: contribution recast as measurement protocol + cost accounting;
  criterion treated as diagnostic; certificate sentence notes effective n=3.
* FM-4: removed 225,000 / 317x / 4.4M cross-host multipliers; keeps ~16x
  order of magnitude with cross-host qualifier.
* FM-5: McNemar p removed; cites cell / instance-layout / layout cluster
  intervals (all span zero).
* FM-6: criterion defined at first use; stage-clock sentence split; main text
  keeps one name table in Section 2.4, A20 row aligned.
* FM-2 not done (abstract frozen, Plan B): remains the single residual shared
  FM; m-2 not done. Body 13 pages, refs p.13, Overfull 0, abstract unchanged;
  appendix 12 pages, 0 errors, 0 Overfull.

## r85 (2026-12-30) - r84 cold read (readability surgery + unit checks)

* AL1-AL4: rewritten Section 1.1 (task/two paths, three deliverables, takeaway),
  three short findings in Section 1.2 in place, positive main clauses in
  Section 6 opening and Section 9; number load cut in Section 1.1.
* FM-1/FM-2: Section 2.4 six-row name table (T9, T9-bot, T10, H1-H3, PF, VF);
  T10 is the third host, T9-bot the second generator; Section 1.2 heading and
  content start in the same column.
* FM-3: Table 4 caption defines cal 5,400 = 9 workers x 600 and held-out
  1,800 = 3 workers x the same 600; paired accuracy intervals from a 60-batch
  bootstrap (cal always-R 91.0 [89.6,92.5], criterion 86.0 [83.8,88.3],
  diff -5.0 [-7.2,-2.9]; held-out 87.3 [84.8,89.7], 84.3 [81.4,87.1],
  diff -3.0 [-5.4,-0.7]); LOO diff -3.5 [-4.1,-2.8].
* FM-4: Section 6.4 states 13,800 = 600 corrections x 23 workers and that the
  bracket is worker-level replicate variability; renamed leave-one-worker-out;
  leave-one-batch-out refit over 60 batches agrees on 82.35% (11,364/13,800).
  exp/r85_units.py -> exp/out/r85_units.json.
* FM-5: Section 6.6 and Table 6 caption name the three engine shapes
  (masked/sparse, flip/dense, mixed/sparse) and the two dense shapes not run
  inside either engine.
* M1-M7: evaluation sets; T9 tuple order; DuckDB archived labels; overlay |D|
  units; certificate premises at first mention; "where that form stops agreeing
  inside two engines (6/12)"; order-controlled tuple reference to Section 2.4 /
  Appendix Table A21; list of four fitted pairs.
* Body 13 pages, refs p.13, Overfull 0, abstract byte-identical; appendix
  12 pages, 0 errors, 0 Overfull.

## r84 (2026-12-30) - r83 cold read

* FM-1/P0-1/P0-2: always-scope dominance stated first; deliverable reset to
  cost accounting, break-even form, empty-band certificate; one-time build
  measured by exp/index_build_cost.py (0.40/1.55/4.44/5.02 s at 0.29/1.0/2.85/
  3.25M rows; 5.02 s = 16.3x the 0.307 s sum T_R of 13,800 decisions and 317x
  the 0.0158 s oracle headroom; do-not-build on this workload).
* FM-2/P0-3: Table 6 replaces the 401-row-only table with instrument x crossing
  plus frozen/refit/LOO agreement; exp/engine_loo.py -> engine_loo.json gives
  LOO 4/12 (SQLite) and 6/12 (PostgreSQL); boundary restricted to the
  per-element cost instrument.
* FM-3: every six-cell win names replay host T9; repeat-host reversal shares
  the sentence. FM-4/P0-4: new Table 1 defines the three whole-table objects and
  the build; overlay baseline and k unit named.
* FM-5: A11 scored-only (SDUD 17 scored crit 16/cut 17; with DME 20 scored
  18/18). FM-6/P0-5: 6 main tables; A18-A24 carry moved tables, incl. the 12
  never-fit scopes (A22) and held-out/external tables (A23/A24); Sect. A.25
  carries moved prose. FM-7: regret, process, quarter defined.
* Minors m1-m12: all landed (see README r84 paragraph).
* Body 13 pages, refs p.13, Overfull 0, abstract byte-identical; appendix
  12 pages, A1-A24, 0 errors, 0 Overfull.

## r83 (2026-12-30) - final acceptance check

* Final check caught Table 11 mixing estimators: replay T9 and PostgreSQL off
  were paired medians, SQLite off/on were p50 B/R. Engine columns now all use
  p50 B/R: PostgreSQL off 0.669 / 0.825 / 0.559 (was 0.630 / 0.809 / 0.564);
  SQLite off/on and replay T9 unchanged. Caption names the statistic per column.
* 6.6 text range corrected from 0.51-0.84x off to 0.51-0.83x off (off p50 range
  over SQLite and PostgreSQL is 0.508-0.825); 0.96-0.97x on unchanged.
* docs/acceptance-map.md: external-scope heading back to Table 9 and six-cell
  heading back to Table 10; count note 18/20; new Table 11 entry (19 items,
  0 missing files). No change to paper page count (13, refs p.13, Overfull 0),
  abstract unchanged, no new timing.

## r82 (2026-12-30) - r81 cold read

* FM1: Sect. 1.1 first paragraph names the deliverable (planning boundary and
  diagnostic); positioning paragraph gives all three paired regret differences and
  the n>=2,000 bucket (+0.23% vs always-B +18.5%).
* FM2: Figure 1 caption and 1.1 carry the engine contrast; new Table 11 lists the
  three matched 401-row shapes for replay T9, SQLite off/on and PostgreSQL off.
* FM3: 20/25 vs 21/25 removed; scored counts 18/20 each in 6.4 and 1.2. Table 9
  A6534 tick stays correct (stored n=441, k=37: k+dp=164 > kappa*n=94 -> scope,
  matching measured 1.18); the r81 reviewer used n=4,410, a digit slip.
* FM4: external-scope paragraph names transfer of form, not separation.
* FM5: six per-layout held-out accuracies (77.8-98.8 criterion, 79.0-93.3 cutoff),
  18-cluster CI [-3.4,6.1], six-layout CI [-6.7,8.7]; engine refits marked in-sample.
* Minors m1-m10: cutoff sentence direction, caption tag r81, paired-row direction,
  14.1 us always-scope, 2.9e5, (threshold, epsilon) placements, repeat-host range.
* Body remains 13 pages with references on p.13, Overfull 0; appendix 9 pages.

## r81 (2026-12-29) - r80 cold read

* FM-1: Table 8 reconciles the 2,940-cell grid (cutoff 88.0%) and 13,800 replay
  decisions (52.8%) by scope-size weighting; lower panel names the three evaluation
  objects; new exp/heldout_reconcile.py -> exp/out/heldout_reconcile.json.
* FM-2: 401-row sentence separates Table 4 (+14.1%), probe-inclusive router (25.0 vs
  14.1 us) and rule (9) coinciding with scope (Table A14, net 0.00%).
* FM-3: engine section states the two-parameter inequality is a replay-instrument
  model (B-tree probe, shared COMMIT, set-based UPDATE) with Table A12 stage clocks.
* FM-4: Table 7 last row reports paired process-cluster regret differences and 95%
  CIs for calibration, held-out and 23-process LOO (+1.09 [0.91,1.26], +0.93
  [0.82,1.18], +0.42 [0.22,0.64] points of sum T_R); exp/table7_ci.py regenerates.
* FM-5: roadmap in 1.1, plain definitions of n/k/dp/n0, two-population paragraph,
  shorter dense passages; body 13 pages, refs p.13, Overfull 0; appendix 9 pages.
* Minors: external-scopes caption tag r80; 0.90x verification-only; Table 10 caption
  kappa 0.2143318; Theorem 4.7(c) in appendix; Table A9 Platt in-sample; r61/r63
  removed and citations remapped; |D| split; 16.7-million-row store; mean wording;
  394-row equation antecedent; y_r unified to v_r.

## r80 (2026-12-29) - B1: all 12 SQLite durability-on cells surfaced

* B1 closed with the existing full counterfactual `exp/sqlite_durability.py` ->
  `exp/out/sqlite_durability.json` (3 processes x 30 paired reps per cell, random arm
  order, state restored outside the clock, checks passed in all 12).
* Sect. 6.6 now reports all 12 cells: band ahead at p50 in every cell, B/R 0.72-0.97 on
  against 0.20-0.80 off; 401-row cells 0.96-0.97. The two formerly printed cells agree
  (401/mixed 0.51 -> 0.96; 412,875/masked 0.32 -> 0.72).
* Appendix Table A17 lists off/on p50 ratios and the on paired median with 95% interval
  for all 12 cells; source paths are in the caption. Artifact statement now says
  Appendix A (Tables A1-A17). Abstract unchanged; body 13 pages, refs p.13, Overfull 0;
  appendix 9 pages, Overfull 0.

## r79 (2026-12-29) - isolated cold-read r78 (80.6/100, Borderline -> Weak Accept, 0 fatal, 6 FM, 13 minor)

* Full A-class package applied; abstract byte-identical, body ends page 12, references
  start page 13, Overfull 0, appendix 9 pages (0 overfull), tags release v1.0-pvldb20-r79.
* D1/A3: Sect. 1 opens with the general form (stored verdicts x threshold-rule table x
  retroactive edits), names Medicare as one published instantiation; two recent PVLDB
  references added (Kaminsky et al. 2024, 18(4); Hu and Miao 2026, 19(11)).
* D2: Table 8 caption tag r77 -> r78; artifact statement adds Appendix A (A1-A16).
* FM-01: Sect. 6.6 and Table A3 caption distinguish the refit's own agreement (5/12
  SQLite, 6/12 PostgreSQL) from the frozen tuple's agree column (6/12 each).
* FM-02/FM-03: Table A6 caption states the ratio-of-medians vs paired-median estimator
  difference and points to A1; Table 7 caption adds held-out ties 3/1,800; Table A6 and
  A1 source paths are explicit, A12 gets its stage_split.json source.
* FM-04/FM-05/FM-06: regret citation now Table 7 with costs in Table 4; Sect. 5 and 6.1
  define 42,116 as gross sum |Delta_c| with the batch-end assertion; both SHA-256 digests
  printed in full; Sect. 4.4 moment relaxation compressed with the extremal LP argument
  in Appendix A; Table 4 keeps p50 / p99 and ratios, batch half-widths moved to
  Appendix A; Sect. 1, 4, 6 open with takeaways.
* Minors: Eq. (2) written min <= v_r(t) < max; 11.3 ns in Sect. 2.4 marked a memory-
  latency figure unrelated to c_R; the 2.6 us probe marked T9 host; Q/c_R rows (266,
  411) and c_B values added to Table 6 caption; Sect. 6.2 archived label; per-claim vs
  per-row normalisation; A12 p50 and A3 paired labels; Table 9 caption host sentence;
  second-generator wins corrected to sparse only; Fig. 1 names instances H1-H3.

## r78 (2026-12-29) - isolated cold-read r77 (81.0/100, Weak Accept, 0 fatal, 4 FM, 6 minor, R1-R10)

* Full package (R1-R7, R9; R3 is the one enlargement). Abstract unchanged; body stays
  12 pages with references starting on page 13 (Overfull 0); appendix grows to 9 pages.
* R1/FM-1: Sect. 6.4 defines *net time* (probe charged only where the criterion routes
  to the band: sum T_chosen - sum T_R over sum T_R = +1.1% calibration, +0.9% held-out,
  +0.4% LOO) and reports the deployment totals over always-scope: veto-first +5.3%
  (calibration) / +4.6% (held-out), probe-first +16.4% / +15.5% (`exp/out/heldout_cms.json`).
  The reference arm against always-R is split into its own sentence (m6), and the
  duplicated bucketed/margin sentence leaves the main text (it is already in Sect. A.16).
* R2/FM-2: Sect. 1.1 finding 2 now opens with "On the primary replay host (T9), with the
  index built, the band wins all six 412,875-row nonempty cases; a second host retimes
  the three dense cells at 1.05-1.20x (Table 9)" - the abstract (frozen) is unchanged and
  the cover letter repeats the host qualifier.
* R3/FM-3: new script `exp/table480_cutoff.py` -> `exp/out/grid480.json` (the 480-cell
  grid of F: 8 n-levels x 10 k-levels x 6 bare layouts; band won 374; s = 0.25 is the
  smallest observed ratio attaining the maximum fit accuracy 91.25% = 438/480 with the
  tied ratio on the band side; strict k/n < 0.25 gives 89.17% on the grid; 36 cells at
  k/n = 0.25, 23 measured band). New Appendix Sect. A.17 and Table A16 per layout;
  Sect. 6.4 cites them. README's "F own 480-cell fit grid" sentence now names the file.
* R4/FM-4: Sect. 1.1 external-scope sentence adds the difference CI spanning zero, the
  unambiguous-scope counts (each rule 18 of 20, both 17), and says the 12/12 fresh set
  separates neither.
* R5/m1: Table 4 caption says the bracket is not an interval around the printed point.
* R6/m2: Table 7 caption names `exp/out/table7_ci.json` as the source of the counts;
  README records the one-decision difference of the `p2_1_lopo_calibration.json` pass.
* R7/m5: Table A15 caption marks Practitioner MUE as effective n = 3 (three codes);
  Sect. 7 (Scope: calibration) says the certificate coverage rests on three codes.
* R9/m3: Sect. 1.1 says "per-code scope sizes in the grid run from 197 to 412,875 rows".
* R10: freeze after this round.

## r77 (2026-12-29) - isolated cold-read r76 (80.5/100, Weak Accept, 0 fatal, 4 FM, 9 minor); shrink only

* Shrink-only pass: no new experiment, no new timing, abstract unchanged, body stays
  12 pages with references starting on page 13.
* FM-4: Table 7 adds 95% process-bootstrap brackets over the 23 processes (2,000
  resamples, seed 20261229) to all four policies' leave-one-process-out accuracy and
  regret: always-R 85.8 [84.0, 87.6], 5.15 [4.15, 6.13]; always-B 14.2 [12.4, 16.1],
  29.31 [28.24, 30.41]; cutoff 0.25 52.8 [52.1, 53.6], 11.38 [10.80, 11.96]; criterion
  82.3 [81.0, 83.7], 5.57 [4.75, 6.39]. New script `exp/table7_ci.py` ->
  `exp/out/table7_ci.json`.
* FM-3: the held-out comparison no longer says the criterion "matches" the constant
  cutoff: 89.2% against 88.0% are not statistically distinguishable (paired difference
  +1.2 points, 95% CI -0.3 to +2.8 over cells and -3.4 to +6.1 over 18 clusters,
  exact McNemar p = 0.13).
* FM-2 readability surgery: Sect. 6.4 opens with a "How to read Sect. 6" signpost and
  plain-language definitions of the private labels; the section is split into
  "Protocol check", "The tuple on a later quarter", "Held-out checks", "25 external
  scopes", "What the criterion needs" and "Positioning"; the margin-binning/isotonic
  details and the worked decisions move to artifact Appendix Sect. A.16.
* Minors: m1 cross-reference fixed; m2 "94/600 band choices against 73-81 realised
  wins" (was mislabelled as band wins); m3 Table 4 caption says the mean of the 60
  per-batch means; m4 the 401-row sentence cites Tables 4 and 7; m5 the display
  equation no longer breaks inside the negation; m6 says the 394-row and 1,005-row
  floors are different row counts; m7 "scope rows, not store rows"; m8 README
  "interval"; m9 Fig. 1 caption "bare-layout kernel cells, not end-to-end runs".
* SD1: Sect. 1.2 "six bare implementations place kappa between 0.03 and 1.72";
  Sect. 2 "a direct evaluator" replaces "naive evaluator".
* Table 8 caption names the DME three-process range and the SDUD shape envelope
  separately (column head now [int.], not [95% CI]); the Appendix section for the
  moved notes is A.16 (Tables A8-A10 keep their numbers).

## r76 (2026-12-29) - isolated cold-read r75 (80.6/100, 0 fatal, FM-1..FM-6, m1-m6)

* FM-1: the 25-scope paragraph now reads "each rule is right on 18 and both on 17"
  over the 20 scopes whose interval excludes 1; at point estimates 20/25 against 21/25.
* FM-2: the artifact URL in the PDF and `\artifacturl` point at tag `v1.0-pvldb20-r76`
  (the r75 tag carried the same numbers; earlier tags carried the 22/25 summary).
* FM-3: the 401-row boundary in Sect. 1.1 is qualified ("on the replay host with a
  resident index") and Sect. 6.6 says the 401-row crossing is a property of that replay
  instrument.
* FM-4 / P1-1: Table 8 gains a `fit` column (`in` = DME programme refit: A6534, A6533,
  A6530, all in-sample; `dev` = path-B dev set: 12 SDUD scopes plus A6534; `--` = in no
  fit); the paragraph splits the counts by fit (in-sample 3: 1/2 and 0/2 unambiguous;
  dev 12: 8/9 and 9/9 of 9; in no fit 10: 9/9 each, A4238 included). `exp/m6_scopes.py`
  writes `fit_sets`, `in_fit`, `n_in_fit` (15) and `in_fit_scopes` into
  `exp/out/m6_scopes.json`.
* FM-5: the sourceless "leave-one-cluster-out gives 18/20 for each" is removed.
* FM-6: the SDUD rows are named as reconstructed from published NDC totals in Sect. 1.1,
  Sect. 6.4 and the threat paragraph; Table A15 records the empty-certificate rate on the
  three ledgers (13.3%, 7.9%, 3.1%) and Sect. 6.5 cites it.
* P1-2: minor fixes: Fig. 1 caption says "317 cells the criterion decides wrongly";
  Sect. 1.1 cross-references the boundary evaluation; Table 5 prints the fresh same-host
  point and range (10.0 / 9.9-10.3 us, 14.4 / 14.2-14.7 us, ratios 1.00 / 1.43 / 13.7 /
  15.3) with the archived 9.5 / 13.7 us run named in the caption.
* P1-3: the three findings end with what a reader does with each result (auditor,
  planner, certifier). P1-4 is a wording change only.
* No experiment was re-run; body stays 12 pages, references start on page 13.

## r75 - review response (definition, adjudication unit, engine stage split, release record)

* Definition 4.1 now covers support multiplicity and directly edited records, states
  that normalization state and index keys are maintained separately, and says that an
  empty verdict delta does not by itself imply an empty state update.
* Section 6.2 prices the IVM arms in absolute time (137.2 / 153.4 us against 13.7 us)
  instead of a ratio with a moving subject.
* Section 6.6 gains *Where the 401-row reversal comes from*: `exp/stage_split.py` puts
  the reversal inside the scope probe (1,566 vs 1,018 us at 401 rows, same audit INSERT,
  UPDATE and COMMIT) and shows the mask's 15.5/15.7 us floor in the replay. Table A12.
* Section 6.5 states that the emptiness certificate is claim-line level, that a
  date-of-service cap judges the day total, and that the four certified codes are
  reported at line level; `tests/test_dos_unit.py` (D1-D4) is the deterministic case set
  and writes `exp/out/dos_unit.json`.
* The 25-scope ledger is regenerated from `exp/m6_scopes.py` at this tag and reports
  20/25 for the frozen tuple against 21/25 for cutoff 0.25, 18/20 for each rule and 17/20
  for both on the unscored-excluded scopes, mean excess 1.29% / 1.34%.
* Tables A13 (per-release MUE ledger) and A14 (criterion net time by scope size) move
  from the body to `docs/appendix-A.pdf`, which keeps the body at 12 pages with
  references starting on page 13.
* `docs/RELEASE.txt` (written by `tools/release_record.py`) pins tag, commit, archive
  bytes and SHA-256, and the build command, so the PDF, the tree and the ZIP are one
  record.

## r74 (2026-12-29) — isolated cold-read r73 (80.6/100, 0 fatal, FM1-FM5, minor m1-m7)
* Release sync (FM1, FM2, PR7): the tag `v1.0-pvldb20-r74` is the first release whose shipped files
  equal the r73 paper. The earlier `v1.0-pvldb20` (and `v1.0-pvldb20-r73`) assets carried an older
  `exp/out/m6_scopes.json`, which is why a reader of those zips saw a 22/25 summary. The shipped file
  is unchanged since r71 and prints criterion 20/25, cutoff 21/25, unambiguous 18/18, fresh block 12/12
  (three NDCs x four shapes, one ambiguous cell 55111025860/heavy), mean excess 1.29% vs 1.34%,
  acc. diff CI [-0.16, +0.08], scope-regret CI [-0.015, +0.019], cluster CI [-0.16, +0.105] /
  [-0.014, +0.023] over 11 clusters. `exp/m6_scopes.py` uses paths relative to the tree root
  (`HERE`/`OUT_DIR`); `data/fetch.py` needs only `data/manifest.json` for the 27 CMS files.
* m6: `tools/acceptance_map.py` rewritten to the r73 numbering — Table 1 system matrix, Table 2
  bounds and second microarchitecture, Table 3 notation, Tables 4-7 as printed, Tables 8-11
  (tail, baselines, 25 external scopes, six scalars at 412,875 rows), Fig. 1 decision map, Fig. 2
  five stages; artifact-only items are marked as not printed. `docs/acceptance-map.md` regenerated
  (17 items, 0 files missing).
* The paper-side changes of this round (FM3 replay medians, FM4 promised metrics removed, FM5 anchor
  numbers, SD1 wording, GA3 host labels, m2-m5) live in the manuscript only; no number in this tree
  changed, and `exp/reconcile_tables.py` still exits 0 on the r73 PDF.

## r73 (2026-12-29) — isolated cold-read r72 (72.0/100, PA2, F-1, FM-1..3)
* P2-3: exp/reconcile_tables.py (also a step of reproduce.py --no-data)
  reconciles Tables 8, 9 and 10 cell by cell against exp/out/paper_tables.json
  (transcribed from the submitted PDF): re-runs p2_r6_tail.py, m6_scopes.py and
  m6_ndc_ledger.py, recomputes the baselines from the 23 replay logs, and
  exits 1 on any moved number.  Table 10 rows are now emitted from
  m6_scopes.json symbols (dagger for the five scopes whose interval spans 1);
  the earlier hand edit had put the dagger in the wrong half-row.
* P0-2 close: artifact Table A11 (seven NDCs behind Table 10: n, k, k/n per
  density, crit/cut counts, Table A5 row prefix) generated by
  exp/m6_ndc_ledger.py -> exp/out/m6_ndc_ledger.json, with an appendix
  paragraph stating how Table A5 (3 NDCs x 7 shapes, whole obligation) maps
  onto Table 10 (7 NDCs x 3 densities); the two NEW inputs (e1_sdud_expanded,
  e1_dme_A4238) are in exp/out and byte-identical to the originals.
* P0-5 / m-9: Table 10 verdict columns are three-valued (check, cross, dagger =
  interval spans 1, not scored); the five dagger scopes (A6530,
  00228306111/sparse, 00228306111/dense, 43547040650/dense, 68382011605/dense)
  are named in §6.4; m-10 adds the resampling units (25 scopes; 11
  programme/NDC clusters). Abstract unchanged; paper still 13 pages, no
  overfull box; appendix 7 pages.

* F-1 (path A, narrowed scope): §1.2 and §6.4 are rewritten on one frozen
  tuple. On the 25 external scopes (4 DME, 21 SDUD) the frozen inequality
  (kappa 0.21433, dp 127.397, Table 7 record 2) is right on 20/25 against
  21/25 for cutoff 0.25; mean excess 1.29% vs 1.34%; 5 intervals span 1, on
  the 20 non-ambiguous scopes both rules are 18/20. Scope bootstrap acc diff
  [-16,+8] points, regret saving [-1.5,+1.9]%; 11-cluster bootstrap
  [-16,+11] and [-1.4,+2.3]% (exp/out/m6_scopes.json). The DME scopes are an
  in-sample illustration (their own fitted tuple, 17/21 SDUD).
* P2-1: independent fresh set exp/out/e1_sdud_fresh.json (3 new SDUD NDCs x
  4 densities, 12 scopes): both rules 12/12, mean excess 0.00%, 1 ambiguous.
* FM-1: leave-one-process-out refits are now recomputed in
  exp/p2_1_loo_refit.py from the 23 replay logs (exp/out): 82.3% over 13,800
  decisions, 2,437 errors, regret 5.571%, net time +0.42%, 95% CI 81.0-83.7
  (process bootstrap), per-fold 77.8-88.7; the pooled refit gives 82.35% and
  2,436 errors. Table 9's last column is labelled leave-one-process-out.
* FM-2: 25-scope table regenerated from the portable exp/m6_scopes.py; per
  cell 95% interval added (3-process range for DME, shape envelope for SDUD),
  dagger marks an interval spanning 1; legacy hard-coded exp/out scope
  scripts removed from the tree; all inputs committed.
* Ties: exact ties (t_B=t_R, both correct) 1/5,400 and 4/13,800, replacing
  the earlier 7/15,600.
* P1-1 path B: exp/p1_1_path_b.py fits (kappa, delta_p) by grid search on a
  dev split of the 25 external scopes (dev: four SDUD NDCs and A6534;
  test: the other three NDCs and A6533, A6530, A4238). Zero dev misses on
  kappa in [0.235, 0.699], delta_p in [67, 799]; the centre (0.454, 481) is
  right on 9/10 decisive test scopes, as are the frozen tuple and cutoff
  0.25; leave-one-cluster-out gives 18/20 for both. §6.4 one sentence,
  artifact Table A7 (Appendix A, with fit/certification labels).
* P2-2: exp/p2_1_calibration.py (already in tree) -> artifact Tables A8-A10:
  leave-one-process-out margin bins, isotonic (ECE 2.4%, AUC 0.677) and
  Platt (ECE 4.6%, AUC 0.668) calibration, and the regret CDF against
  always-R (cheaper on 4.44% of corrections, cluster CI 4.10-4.76; costlier
  7.89%; tie 87.67%; net +0.42% of sum T_R; oracle regret 5.57% vs 5.15%).
  §6.4 carries two sentences; tables generated by exp/p2_1_tables.py.
* P1-4: exp/p1_4_sgen_boot.py resamples the 340 second-generator cells
  (20,000 draws): criterion 328/340 vs cutoff 265/340, +18.5 points (CI
  14.4-22.6); regret 0.71% vs 30.8%, saving 30.0 points (CI 17.4-45.7).
  §6.6 sentence now carries the intervals and the shared-fit caveat.
* §1.2, §6.4, §6.5, §7 and Conclusion aligned to 25/20/21 and to the fresh
  12/12; prose compressed in eleven passes to keep 13 pages.
* Abstract unchanged. 13 pages, references on p13, no overfull box.
## r72 (2026-12-29) — isolated cold-read R6–R10 (P2)

* R6: `exp/p2_r6_tail.py` -> `exp/out/p2_r6_tail.json`, 13,800 leave-one-
  process-out decisions in four scope-size buckets (2,000 process-cluster
  bootstrap). New Table 8 and one §6.4 paragraph: the criterion is cheaper
  than always-scope in the veto region only (n < 594, 43.1% of sum T_R, net
  0.00%), costs +4.58% and +14.26% in the two middle buckets and +0.23%
  (CI -0.15 to +0.61) at n >= 2,000; no bucket turns negative, so it is a
  boundary and planning diagnostic, not a tail saver.
* R7: Table 10 lists all 25 external scopes (4 DME, 21 SDUD) with n, k/n,
  B/R, criterion and cutoff 0.25 verdicts; criterion 22/25, cutoff 21/25.
* R8: the engine result (SQLite and PostgreSQL each take the band in all 12
  cells on the whole obligation) is now stated in §1.2 and §9.
* R9: the cross-layout 6x6 matrix table is removed (its diagonal/off-diagonal
  numbers stay in the text); §5 and §6 prose shortened in step.
* R10: the second-generator sentence is descriptive (b = 63, c = 0, regret
  0.71% vs 30.8%; cells share fits and one generator).
* Abstract unchanged. 13 pages, references on p13, no overfull box.

## r71 (2026-12-29) — isolated cold-read P0/P1

* P0-R1: `docs/appendix-A.pdf` and `docs/appendix-A.tex` (Tables A1-A6) and
  `exp/out/m6_scopes.json` (the 25-scope ledger, 4 DME + 21 SDUD) are in the
  tree and in the release asset; README and `docs/claim-to-code.md` carry a
  numbering note that maps pre-r70 "Table 10" to Appendix Table A3 and
  "Tab. 9 / second programme" to Appendix Table A1.
* P0-R2: one denominator everywhere: 82.3% pooled over 13,800 replay decisions
  (in-sample refit, an upper bound) and 81.0% (95% CI 79.5-84.2) as the
  leave-one-process-out mean over 23 folds; Table 8's third column header and
  note, §1.2 and §6.4 agree.
* P0-R3: ties 7/15,600 given with its denominator; the 600 corrections by kind
  (cap/pair/rel = 316/251/33) in Table 4's note; the PTP additions/removals no
  longer point at Table 6; the 16.7x store range points at §2.2.
* P1-R4: §6.6 adds Table 10 (six cells at n = 412,875) and the three
  "on the second host (T9)" qualifiers; §6.4 says the selector would refuse
  exactly these cells.
* P1-R5: §6.4 adds the four-step decision box (i)-(iv).
* Abstract unchanged. 13 pages, references on p13, no overfull box.

## v1.0-pvldb20-r65 - 2026-12-28 (S1–S5 closure; real-data whole-obligation arm)

* Added the P4 real-data arm: the archived 427 MB CMS Medicaid SDUD prefix
  (three NDCs, 21 cells) now runs R, fixed B and probe-first (PF) through
  write-back with 40 paired repetitions and 95% bootstrap intervals. All 21
  cells pass the pre-timing delta/support check. New artifact Table A5 lists
  every cell; `exp/out/e1_sdud.json` carries the raw timings.
* §6.6 now counts four evidence tiers (published-release certificates,
  external-scope decisions, generated-stream pricing, real-line whole-
  obligation timing); Conclusion updated accordingly. Abstract unchanged.
* Paper remains 13 pages: 12 pages of content + 1 page of references.

## v1.0-pvldb20-r64 - 2026-12-28 (PVLDB review fixes; appendix moved to artifact)

* Appendix A moved out of the paper into `docs/appendix-A.pdf`: Tables A1–A2
  unchanged in content, plus Table A3 (both engines' whole-obligation cells
  with absolute p50 times) and Table A4 (seven-layout fittings). The paper now
  cites `artifact Table A1–A4`.
* Controlled replay defined in §2.4; host qualifiers added to §1.2, §6.6,
  Table A1 caption, and conclusion. §1.2 compressed to two headline numbers
  per paragraph; stage names defined in §1.1; worked example added in §6.4.
* Engine paragraph reconciled with the archived cells: 12 cells per engine
  (24 total), 12/12 p50 wins per engine, three 401-row cells per engine.
  Frozen tuple predicts 6/12 per engine; least-squares engine refit gives
  SQLite κ′=0.409, Δp′=4,554 (5/12) and PostgreSQL κ′=0.150, Δp′=266 (6/12).
* Notation unified: S−B+1<l in all three places; N defined as day count.
  Table 9 fitting caption states k* = κ·394−Δp. Verification-only 0.92× notes
  the probe-inclusive 0.581. Host split recorded in Threats. Reference list
  adds three 2024–2025 SIGMOD/VLDB entries.

## v1.0-pvldb20-r56 - 2026-12-28 (durability-on counterfactual; reference mix 22.9%)

* New `exp/sqlite_durability.py` runs the Table 10 whole-obligation transaction under durability on (SQLite `journal_mode=DELETE`, `synchronous=FULL`, same 3,253,957-row store, 3 processes x 30 paired reps) on all 12 Table 10 cells (4 scopes x 3 shapes, flip dense). The band wins at p50 in 12/12: full B/R spans 0.72-0.97; 401/mixed rises from 0.51 to 0.96, 412,875/masked from 0.32 to 0.72; durability off moves B/R by up to 0.57 points in favor of the band. p99 reverses in two 401-row cells (1.09x); checks pass on all 12 cells; stored in `exp/out/sqlite_durability.json`.
* Table 10 gains a `full` column with all 12 durability-on p50 B/R values; Sect. 6.6 reports 12/12 p50 wins, the 0.72-0.97 range, the up-to-0.57-point shift and the two-cell p99 reversal. Abstract unchanged (frozen).

* Text compressed to keep 13 pages: body and ACK end p12, p13 REFERENCES alone. Artifact manifest/expected/claim updated; audit clean (89 scripts); reproduce.py --no-data all assertions hold.

## v1.0-pvldb20-r55 - 2026-12-28 (second generator: relative-score rule family; abstract frozen)

* Added a second generator, relative-score claims (float score, rule s > lambda, no cap; moved 0.80 -> 0.40, standing 0.60; densities 0.060/0.300), to test whether the break-even result is specific to the cap/unit generator. New `exp/second_generator.py`: same 4 scopes x 3 shapes x 2 densities plus 4 empty cells, 3 processes x 60 paired reps, state reset outside the clock, checks all pass. Table 9 bottom block: band wins 5/24 non-empty cells (44,606 sparse 0.90-0.96; 412,875 masked/mixed sparse 0.97), loses 412,875 dense (2.63-3.18x) and all 401-row cells (1.25-1.40x); fitted boundary moves with per-element costs (kappa 0.214 -> 0.031).
* New `exp/second_generator_criterion.py`: fit verification-only R(n) and candidate-gather B(k) on one instance, freeze kappa=0.031 and dp=251, score 10 n x 12 k = 340 held-out (n,k) cells over three held-out instances: Eq. (9) 328/340 = 96.5%, cutoff k/n < 0.25 265/340 = 77.9%; b=63, c=0; regret 0.71% vs 30.75%.
* Sect. 6.5/6.6: Table 9 gains the bottom block and caption now names both generators; a new "Second generator" paragraph reports 5/24 wins, the fitted boundary and the 328/340 vs 265/340 check. Text compressed to keep the 13-page red line (body and ACK end p12, p13 is REFERENCES alone). Abstract unchanged (frozen in CMT).
* Artifact: manifest, claim-to-code and expected.json updated; audit clean, reproduce.py --no-data all assertions hold.

## v1.0-pvldb20-r54 - 2026-12-28 (round-24 rewrite: readability, constant-cutoff transfer, durability wording; abstract frozen)

* Readability rewrite (§6.4–6.6, §1.3, Related Work headings): claim-first
  paragraphs, fewer inline numbers (ratios and p99 in Table 10 caption,
  trace totals in exp/out/closed_loop.json), compressed fragments replaced
  by full sentences. Table 2 caption defines PF/VF and the archived selector.
* §6.6 second programme: constant selectivity cutoff k/n<0.25 matches the
  criterion's accuracy class on the (n,k) grid but puts all three DME
  scopes below 0.25 (0.084, 0.033, 0.098), predicts the band, and is wrong
  3/3 while (9) predicts scope with margins 210/59/98.
* Durability scope stated wherever engines are compared: "whole obligation
  with durability off" in §1.3, §6.2, §6.6, Table 10 caption and Conclusion;
  Table 10 caption adds B/R ranges and p99 reps per engine (SQLite 90, PG 30).
* §6.1 flip attribution fixed to 42,116 archived / 42,111 deterministic
  rerun; held-out misroute cost labelled 4.20% of summed recompute (3.31%).
* Artifact README: kappa bullet corrected (0.4414 recorded scan-first
  sensitivity; 0.214 order-controlled normative). No data or script changed;
  audit clean (86 scripts), reproduce --no-data all assertions hold.
* Abstract unchanged (frozen in CMT); 13 pages, body and acknowledgments end
  p12, p13 is REFERENCES alone.

## v1.0-pvldb20-r53 - 2026-12-28 (round-23 review fixes; PostgreSQL second engine; notation; abstract frozen)

* Abstract frozen (CMT upload unchanged). Sect. 1.2 and Conclusion limit
  the 401-row loss to the Python controlled replay (1.12-1.23x) and name
  the SQLite / PostgreSQL whole-obligation win (0.51-0.80x).
* Added PostgreSQL 16.4 as a second whole-obligation engine on the same
  exp/sqlite_obligation.py store and transaction: 12 cells, 3 processes x
  10 paired reps, synchronous_commit=off; checks 12/12, band wins 12/12,
  B/R 0.12-0.88 at p50 (401: 0.56-0.83), p99 max 0.875. Table 10 adds a
  PG B/R column and host/durability caption; Section 6.6 reports it.
  New exp/pg_obligation.py and exp/out/pg_obligation.json (+ per-process
  p1-p3 and meta); manifest, claim-to-code and expected.json updated.
* Section 6.6 range corrected to 0.70-0.95 against 1.05-1.27 at 6,969 /
  44,606 rows (0.51-0.60 only at 412,875); p99 reversal cells named;
  closed-loop code-win sentence gives 0/1.4/11.1% and the two then one
  code counts; PostgreSQL restricted-obligation sentence points to
  Table 10's separate 3,253,957-row instance.
* Table 5 notation now table* (both columns, 8 pt), cited in Section 4.2;
  Tables 3, 4 and 10 called out; Section 4.2 adds the five-stage scope
  sentence (probe through write-back, COMMIT in Table 10, build/re-key
  separate); Table 10 caption includes host, durability, p99 over 90 reps.
* Page red line preserved: body and acknowledgments end p12 (y=703.6),
  p13 is REFERENCES alone; 13 pages.

## v1.0-pvldb20-r52 - 2026-12-28 (S5 notation + worked decisions; E1 DME second-programme timing; abstract frozen)

* Added Table 5: notation for Sect. 6 (kappa, Delta p, n0, n0+Q, Q, sigma,
  PF/VF, masked/flip/mixed), and a worked-decision sentence continuing the
  Sect. 3.3 950/960 example at n=401, k=2.
* Added Sect. 6.6 "Second programme": same 4->6 DME Supplier Services MUE
  cap move on three scopes A6534 / A6533 / A6530 (n=441 / 2,097 / 10,262;
  k=37 / 69 / 1,009), aggregate-derived claim lines, 3 processes x 60
  paired reps. T_B/T_R = 1.18 / 1.11 / 1.04, R wins 3/3; fit gives
  kappa 0.110, Delta p 221, n0 2,006 rows (against 0.214 / 127 / 594),
  criterion predicts R at all three with margins 210 / 59 / 98.
* Added exp/e1_dme_boundary.py and exp/out/e1_dme_boundary.json; manifest,
  claim-to-code and expected.json updated (stored run, structure asserted).
* Sect. 7 scopes the certificate to two public programmes and names the
  three DME scopes as aggregate-derived claim lines.
* Page red line kept: body and acknowledgments end on p12, p13 begins with
  REFERENCES; abstract unchanged from r46.

## v1.0-pvldb20-r51 - 2026-12-28 (round-21 page red-line fix and S3/S4 wording; abstract frozen)

* Text-only revision: no data, script, table value or number changes.
  Corrects the r50 page-budget claim; r50 remained 13 pages with the last
  sentence of the conclusion and acknowledgments on p13.
* Page red line fixed: body and acknowledgments now end on p12 (bottom
  y=708.6) and p13 begins with REFERENCES at y=85.4; abstract unchanged
  from r46.
* Sect. 6.5 completed the DME certificate wording: K is Tot_Suplr_Clms
  summed over rental rows of an (NPI, code) group; 32 positive-to-positive
  upward edits (15 zero-to-positive excluded); boundary sentence for the
  single group mean inside the band (A7021, mu=1<2).
* Sect. 1.2, 1.3 and 6.6 scope the thirteen certificates to the
  Practitioner programme and report one DME move (A7021); Sect. 7 states
  that the certificate covers two public programmes while timings and the
  (n,k) grid are one programme's generated claims.
* Condensed Sect. 6.5, 6.6 and Related Work; removed the unreplicated
  "within 0.1 us of parity" clause.

## v1.0-pvldb20-r50 - 2026-12-27 (FM-1: second public rule programme, DME Supplier Services MUE; abstract frozen)

* Added a genuinely separate public rule programme to Sect. 6.5: twelve
  quarterly DME Supplier Services MUE releases (2024 Q1 to 2026 Q4) and the
  CY2024 DME by Supplier and Service release, a different provider type and
  rule file from the Practitioner MUE analysis.
* DME MUE releases contain 32 upward edits between positive caps on 32 codes
  (15 zero-to-positive introductions excluded; zero marks no active cap).
  Linking 20,271 supplier-code rows over 14 carried codes with the same
  aggregate certificate using claims K as the line-count floor (each claim has
  at least one line) gives 1 certified empty (A7021: 35 services in 35 claims,
  S-K+1=1<2), 9 undecided, 4 inside on the mean, 0 forced overtake and 18
  unobserved; no carried code with a group mean inside the band is certified
  empty.
* Added exp/fm1_dme_programme.py and exp/out/fm1_dme_programme.json; manifest,
  claim-to-code.md, README, expected.json and reproduce.py updated. Abstract
  unchanged from r46; body and acknowledgments end p12, references p13.

## v1.0-pvldb20-r49 - 2026-12-27 (FM-1: expanded held-out MUE transitions; abstract frozen)

* Expanded the Sect. 6.5 held-out certificate sample from one 2026 Q1
  baseline-relative season (16 increases) to all five consecutive quarterly
  transitions of the six public Practitioner MUE releases (2025 Q1 to 2026
  Q4): 53 upward edits on 53 distinct codes.
* Results: 3 certified empty (again 21085, G0465, 0562T), 8 undecided,
  5 inside on the mean, 37 unobserved; 16 of 53 carried, 3 certified among
  carried; zero non-empty false empties.
* Added exp/fm1_heldout_seasons.py and exp/out/fm1_heldout_seasons.json;
  manifest, claim-to-code.md and reproduce.py updated. Abstract unchanged
  from r46; body and acknowledgments end p12, references p13.

## v1.0-pvldb20-r48 - 2026-12-27 (round-20 text fixes; abstract frozen)

* Closed-loop zero-edit wording corrected in Sect. 6.6 and Sect. 9: VF ties R
  (paired median ratio 0.999, 95% CI 0.975-1.017), PF below R in process 1
  only; per-tier median process and zero-edit R totals stated.
* Held-out/transfer wording scoped to held-out cells and quarters of the
  same generator; McNemar p=0.13 marked descriptive.
* SQLite derived-query numbers added to Sect. 6.2; Drools row removed from
  Table 1; Table 2 three-store caption, Table 5 rounding note, p99 contrast
  added to Sect. 6.6.
* Related work and threats trimmed; body and acknowledgments end p12,
  references p13; abstract unchanged from r46.

## v1.0-pvldb20-r47 - 2026-12-27 (B1 engine obligation, B2 certificate coverage; round-19 revisions)

* Added SQLite 3.53.1 whole-obligation experiment (Table 9): 12 cells,
  3 processes x 30 paired reps, B/R 0.20-0.80 at p50, band faster 12/12.
* Extended the empty-band certificate to all 29 ever-moving codes and a
  held-out 2026 Q1 MUE season (Section 6.5): 18 carried, 16 of 25
  increasing codes carried, 16 held-out moves, zero non-empty mislabels.
* A-section fixes: k/n = 0.303 provenance, removed duplicate scope sentence,
  three 2024 SIGMOD Companion references, README/claim table numbering,
  transfer range wording; abstract frozen.
* Added exp/sqlite_obligation.py, exp/certificate_coverage.py; manifest,
  docs/claim-to-code.md and reproduce.py updated; body and refs end p13.

## v1.0-pvldb20-r46 - 2026-12-27 (text, one derived table; round-18 cold review)

* Named the controlled replay in Sect. 6.6 and separated the
  verification-only accounting in Sect. 6.1.
* Added per-run medians/bootstrap intervals, k/n density definition,
  constant-cutoff comparison (McNemar p=0.1305), 6x6 transfer matrix,
  obligation exits and robustness summaries.
* Added exp/r46_analyses.py, exp/out/r46_analyses.json; manifest and
  docs/claim-to-code.md updated; audit clean.
* Removed the grid figure from the body for space; body and ack end p12.
## v1.0-pvldb20-r45 - 2026-12-23 (text only: round-17 numerical precision)

Seventeenth review (EA&B; 86.5, accept with conditions: 0 fatal, 3
fixable-major F1-F3, 3 minor m1-m3; no new experiment). All changes are
wording in the manuscript; no code, record or timing changed.

* **F1 held-out error counts.** Sect. 6.4 now says "57 false admissions
  and 36 false refusals in the median replay (per 600 decisions; 46/33 on
  the fitted quarter)". The old "(54/33)" were the medians of the two
  marginal count lists (54 admissions, 33 refusals); they do not come from
  one replay: 54+33 = 87 of 600 implies 85.5%, not the stated 86.8%. The
  median-agreement replay has 46/33 (79 of 600 wrong, 86.8%), and the text
  now gives that pair. Held-out replays: 55/35, 57/44, 57/36.
* **F2 process spread.** Sect. 6.6 writes "against a 23% spread of R's
  three process totals around their median (227.4, 200.2 and 181.6 ms)"
  instead of "a 20-23% spread of the process totals". R totals across the
  three processes: (max-min)/median = (227.35-181.63)/200.17 = 22.8%; the
  20% end was (max-min)/max; at zero edits B/PF/VF spreads are 21.9 / 14.6
  / 20.2% around the median.
* **F3 "conservative" direction.** The frozen tuple selects the band 94
  times per 600 in every replay (15.7%), against 73-81 actual stopwatch
  wins (12.7% pooled) and 57 false admissions to 36 false refusals. Sect.
  6.4 now reports the over-admission instead of "the frozen tuple errs
  conservative", and labels 7.29 / 36.8 as the calibration refit (the
  frozen tuple is kappa 0.214 and c_B 34.1 in Table 5).
* **m1 Table 2 caption.** Removed "cross-process sd 0.002-0.004": no unit,
  no definition, no field in `tab2_main.json` / `w12_results.json`.
* **m2 Sect. 2.2.** "|D| from 10^6 to 1.7e7" contradicted the Table 2
  instance at 0.29e6; now "from 2.9e5 to 1.7e7".
* **m3 Abstract.** "0.51-0.92 times the scope-recomputation latency" is
  now "median ... latency", matching the p50 table and the two p99 sign
  reversals of Sect. 6.6.
* **Text.** 13 pages; body and acknowledgements end on p12, references
  alone on p13. No table number, record or claim row changed.

## v1.0-pvldb20-r44 - 2026-12-23 (text and one stored record field: F1-F3, m1-m4)

Sixteenth review (EA&B; 85.8, accept with conditions: 3 fixable-major, 4
minor; no new experiment). All changes are wording plus one stored record;
no timing was re-run.

* **F1 rule count.** The rule count was written as `10^3` (Table 2 caption,
  Sect. 6.1, Sect. 2.2) and extracts from the PDF as "103 rules"; it is now
  written `1,000` in all three, matching `w12_results.json` `n_rules = 1000`
  at `pi_c = 0.01` (10 distinct rules per batch of 1,000 = 1%, 60 batches,
  600 corrections).
* **F2 closed loop.** The break-even edit rate (0.17 edits per 144
  corrections, 0.12%), derived from a 0.8% gap that the same paragraph
  calls inside process noise, is deleted from Sect. 6.6, and the
  conclusion's "once value edits exceed 0.1% of corrections" is replaced.
  The paragraph now states the measured tiers: only VF is below R at zero,
  by 0.8% at the median process (0.2-2.7% in the three processes, against a
  20-23% spread of the process totals); no routed path wins at zero edits,
  and two edits per trace (1.4%) put every routed path 6-17% above R. The
  conclusion: "at zero value edits no routed path beats plain scope
  recomputation, and at 1.4% value edits every routed path is 6-17% above
  it". The earlier clause "value edits held below the break-even of the
  closed-loop trace" is now "value edits rare enough that re-keying does
  not erase the band's gain".
* **F3 protocol names.** The held-out paragraph now says that 86.8% (86.0%
  pooled) is the same frozen tuple scored on the quarter it was fitted on,
  that the leave-one-process-out of the previous paragraph refits per
  process (81.0%, 82.3%), and that three replays of 600 decisions involve
  no refitting. Sect. 7 reads "86.8% in-sample on its own quarter to
  84.5%"; Sect. 1 carries the same qualifier.
* **m1 record.** `exp/tab2_main.py` reads and pins `n_rules = 1000` and
  `edits_by_kind = {cap: 316, pair: 251, rel: 33}` (from `lat_by_kind` n on
  all three arms, identical) into `exp/out/tab2_main.json`; `expected.json`
  asserts both.
* **m2/m3.** "inside the 6% spread between processes" is gone. Sect. 6.6
  labels both re-key / store pairs: 4.0 us vs 18.1 ms, store 1.4 s /
  104 MB = second host, 412,875 rows / 3,253,957 rows; 9.5 ms vs 2.4 us,
  store 0.83 s / 44.6 MB = reference host, 1,394,553 rows.
* **m4.** `exp/closed_loop.py` docstring: 96 -> 144 corrections, 2.1% /
  16.7% -> 1.4% / 11.1%.
* **Text.** Title, abstract and Table 2 numbers unchanged. 13 pages; body
  and acknowledgements end on p12; references alone on p13.

## v1.0-pvldb20-r43 - 2026-12-22 (two new experiments: the closed loop, the held-out CMS quarter)

Fifteenth review, both required experiments (Experiment, Analysis & Benchmark;
no score). New producers `exp/closed_loop.py` and `exp/heldout_cms.py`; new
records under `exp/out/`; `reproduce.py` gained one smoke step each (closed
loop: one process x one rep, no corpus; held-out: one replay under the corpus
branch) and `expected.json` asserts the deterministic fields of both records.

* **Closed loop** (`exp/closed_loop.py`, `exp/out/closed_loop.json`,
  `closed_loop_p1..3.json`, `closed_loop_percode.json`). One store of
  1,394,553 rows, 12 codes (4 scopes x 3 shapes), one correction sequence of
  144 corrections in 12 rounds, value edits at 0 / 2 / 16 per trace
  (0 / 1.4% / 11.1%), re-key = delete + insert on the flat sorted index.
  Four arms R, B, PF, VF; 3 processes x 12 reps; a full oracle recompute
  every batch (1,728 checks per process, 0 mismatches). Trace totals (ms):
  zero R 200.2 / B 222.5 (1.11x) / PF 206.8 (1.03x) / VF 198.6 (0.99x);
  low R 196.6 / B 230.8 (1.17x) / PF 218.4 (1.11x) / VF 208.3 (1.06x);
  high R 191.4 / B 384.7 (2.01x) / PF 355.8 (1.86x) / VF 352.5 (1.84x).
  p50 288-470 us, p99 6.1-17.3 ms. Index 44.6 MB (32 B per row; keys
  16.7 MB), store build 0.83 s; re-key 9.5 ms against 2.4 us on R;
  q3/flip index build 16.4 ms for a 329 us saving at m* = 50; band wins
  2 of 12 codes (q3/flip -17%, med/flip -1.3%); per-code oracle saves 2.0%;
  phi* = (200.2 - 198.6) / 9.5 = 0.17 edits per trace = 0.12%.
* **Held-out CMS quarter** (`exp/heldout_cms.py`, `exp/out/heldout_cms.json`,
  `heldout_rot_0..2.json`). The frozen order-controlled tuple (kappa 0.21433,
  dp 127.397, probe 3.0 us = 88 rows) scored on the 2026 Q3 practitioner PTP
  (four shards: 2,325,598 pairs, 17,672 codes, 2,633,389 raw rows) plus the
  2026 Q1 MUE season (15,060), n_l 2,848,086, fresh instance and stream
  seeds, 600 corrections x 3 replays. Against calibration: agreement
  86.8% -> 84.5% (pooled 86.0% -> 84.2%), false admit/refuse 54/33 -> 57/36,
  composed fixed 11,969 -> 12,277 us, PF 1.164x -> 1.155x, VF 1.053x ->
  1.046x, extra 3.31% -> 4.20%; refit kappa 0.198 -> 0.162, dp 128.4 ->
  126.4, c_R 7.29 -> 6.27 ns, c_B 36.8 -> 38.8 ns; stopwatch band 9.0% ->
  12.7%. Same CMS programme (generated claims), not a second public workload.
* **Text** (Sect. 6.4, 6.6, 7, 9, 1): the held-out paragraph and the
  closed-loop paragraph added; the closed-loop table is folded into text, so
  there is no Table 8; title, abstract and Table 2 numbers are unchanged.
* 13 pages; body and acknowledgements end on p12, references alone on p13.

## v1.0-pvldb20-r42 - 2026-12-22 (text only: title, abstract, accounting)

Fifteenth review (Experiment, Analysis & Benchmark; no score). Title and
abstract replaced with the review's wording; no new experiment was run and
no file under `exp/out/` changed. Every number restated below was re-read
from the archived JSON before it was written.

* **Title**: "When Does Band Retrieval Beat Scope Recompute? Benchmarking
  Exact Verdict Maintenance under Retroactive Rule Changes" (README,
  `.zenodo.json`, `CITATION.cff` synced).
* **Table 2 / Sect. 6.1**: 600 corrections = 60 batches x 10 distinct rules
  at pi_c = 1%; 316 cap / 251 pair / 33 relative edits on all three arms
  (replaces 56/36/8, 63/31/7, 61/32/7, which had no archived source); 42,116
  archived flips against 42,111 deterministic rerun (seed 20261128); the
  300/300 equality is a separate both-path duel (seed 31337); the archived
  selector row is the old routing rule, a historical control, not Eq. (9).
* **Sect. 5 / 6.4 / 6.6**: four path names fixed (R, B, PF, VF); 24
  cross-store cells reported as 18 agree / 4 false admit / 2 false refuse
  (150.6 us); 82.3% is within-trace leave-one-process-out; 1.16x / 1.05x
  are composed totals from archived arms; Table 7 is one correction from
  probe to write-back at a resident index.
* **Sect. 4.4 / Prop. 6.1**: 0 <= k <= n; no distribution-free lower bound;
  three regions (Delta p >= kappa n vetoes by n; n + Delta p < kappa n
  admits by n; otherwise k or a bound), inside the fitted model only.
* **Sect. 6.2 / 6.3 / 6.5**: PostgreSQL arm is a candidate-count obligation
  (176 vs 178 us), forced BRIN a diagnostic; no "engines dominated" ranking;
  evidence classes named separately; 57 adjacent against 116
  baseline-relative; 13/98 labelled a certificate count.
* **Sect. 4**: support-state example sigma 2 -> 1 (no output) then 1 -> 0.
* 13 pages; body and acknowledgements end on p12, references alone on p13.

## v1.0-pvldb20-r41 - 2026-12-22 (wording only)

Fourteenth review (Accept, no new experiment). Four one-line wording fixes; no
data or code change; every number is the r39 run.

* **Sect. 7 Internal.** Seven further processes of Sect. 6.4's replay on the
  second host give kappa 0.226 and floors 519 / 1,031 rows, inside the
  reference's 23-fit spans; the 600 scopes are the same, k differs for part of
  them because the platform's cap values differ. Drift quoted for the Table 7
  harness (0.95-1.09, reference probe 1,855-2,050 us); the "+/-13% loop"
  sentence is removed (not supported by any archived drift record).
* **Sect. 6.4.** Closing sentence naming the second host's seven processes
  inside the reference's 23-process spans.
* **Abstract.** Index is a precondition, not a charged term; the 6,969 and
  44,606 row split stated (sparse wins, dense loses); 201 words.
* **Sect. 6.6.** p99 sign statement completed (other eleven non-empty cells at
  6,969 and 44,606 rows keep the p50 sign).
* `exp/out/` unchanged.

## v1.0-pvldb20-r40 - 2026-12-22 (hosts and wording only)

Thirteenth review (Borderline -> Weak Accept, no new experiment asked). Six
wording and accounting fixes in the paper; the package records them so the
README and the submission text agree.

* **Host ledger.** Table 7's host and the r33 third host are one machine: two
  vCPUs, AMD EPYC 9Y24, 4 GB (MemTotal 4129432 kB), Python 3.12.11,
  numpy 1.26.4. r39's "3 GB" was the available figure. Paper: Sect. 7 Internal
  rewritten; Sect. 2.4 names the second host; the Table 7 note carries the host.
* **Paper.** Abstract carries the break-even outcome; "nowhere at 401 rows" ->
  "loses every non-empty band at 401 rows"; paired intervals +/-5% with the
  widest cell; write-back share scoped to the masked cells; ratio definition in
  the Table 7 note (paired median over 180 (rep, process) pairs); kappa 0.2143
  where kappa n = 88,480 is derived; p99 reported; conservative tuple priced.
* **Data.** No file under `exp/out/` changed; all numbers are the r39 run.

## v1.0-pvldb20-r39 — 2026-12-22 (the end-to-end break-even, and cross-batch state)

Twelfth review: the paper could not yet say when a band probe pays once the
whole obligation is paid for. One new experiment answers it; nothing else is
re-timed.

* `exp/e2e_breakeven.py` + `exp/out/e2e_breakeven.json` (+ `_p1..3.json`):
  28 cells (4 scopes x empty/masked/flip/mixed x 2 densities), one store of
  3,253,957 rows, one clock. Four arms: R (scope recompute, unprobed), fixed B
  (probe inside its clock), probe-first, veto-first; four stage clocks; every
  cell asserts that all arms emit the same net delta and leave the same support
  array. 60 reps x 3 processes, order reshuffled per repetition, zero
  contaminated cells. Empty band 2.7-2.9 us at every scope; 401 rows B loses
  every non-empty cell (1.12-1.23x); 6,969 rows 0.93-0.95 sparse against
  1.17-1.27 dense; 44,606 rows 0.70-0.89 against 1.05-1.26; 412,875 rows
  0.51-0.60 sparse and 0.80-0.92 dense. One value edit 4.0 us (R) against
  18.1 ms (flat sorted array); one code's index 9.7 ms; store index 1.42 s,
  104.1 MB.
* `tests/test_cross_batch.py` + `exp/out/cross_batch.json`: five witnesses of
  cross-batch support state, asserted by `reproduce.py --no-data` (5 / 5).
* `docs/acceptance-map.md` (`tools/acceptance_map.py`, helper): per table and
  figure, input SHA-256, command, output, assert-or-record.
* Body: Sect. VI-F and Table 7 are new; the band-over-scope figure is removed
  from the body (the density grid is Fig. 2). Body ends p12, p13 is references.

## r18 -- the reproduction gate the package opened by itself

* `exp/run_duel_big.py` no longer needs `CERTIS_PROTO`: it finds the shipped
  `exp/prototype/w12/run_w12.py`, `certis.py` at the root and `w8_lib.py`, and
  REFUSES to start only when a reader's variable points somewhere without them.
  README said the prototype was not shipped; it is, and the two sentences now say
  where it is.
* `w8_lib.py` read the CMS corpus from a path inside the author's working
  directory, and skipped missing files silently, so a reader's run stopped at
  `[ptp] 0 rows`. It now resolves `CERTIS_DATA`, then `data/raw` and `data/mue`,
  then the archive root; it accepts the long CMS filenames as aliases of the
  manifest names; and it exits with the missing filenames instead of continuing
  on an empty topology. `data/manifest.csv` names the eight Q4 PTP shards and the
  Q2 MUE release as inputs of the duel harness and `run_w12`.
* `run_w12.load_topology` derived the pair order from a set, so the flip count
  moved with `PYTHONHASHSEED` (42,098-42,130 observed). It now derives it from the
  sorted `(x, y)` keys: 42,111 in every process. The paper prints 42,111; the
  archive keeps its 42,116 and `exp/tab2_main.py` pins both.
* `exp/tab2_rerun.py` (new, provenance): re-measures the Table 2 cell rather than
  re-reading it, asserts the three gates, and writes `exp/out/tab2_rerun.json`
  (counts host-free, timings the machine's own).

## r17 — the lossy band gets priced, and Table 1's PostgreSQL row gets a record

* `exp/brin_same_instance.py` + `exp/out/brin_same_instance.json`: on one
  instance, an exact `(code, units)` b-tree band and PostgreSQL 16.4's BRIN at
  four page granularities. 178 us against 176 for the scope scan; BRIN 1,455 /
  532 / 417 / 838 us for 1 / 4 / 16 / 64 pages per range, index 528 / 144 / 48 /
  24 KB. The script asserts that its BRIN cells actually read the BRIN index.
* Table 1's PostgreSQL row said `btree` and had no record behind it; it now says
  `btree and BRIN` and both designs are in the record above.
* Sect. 6.2 states what the measurement says: at these scopes the engine's own
  per-statement cost, the quantity `Delta p` names, is the term that decides.

## r16 — the end-to-end record gets an entry; two untraceable timings leave

* `exp/tab2_main.py` + `exp/out/tab2_main.json`: Table 2 is now read from
  `exp/prototype/w12/w12_results.json` and `w12_out.txt` by a shipped, asserted
  entry (7,260 / 28.7 / 23.6 / 27.0 us, 42,116 flips, missed = extra = 0). README
  and `docs/claim-to-code.md` point at it; `reproduce.py --no-data` calls it.
* The two zero-output pairs (6.0 vs 16.1, 80.6 vs 66.5 us) are withdrawn: the run
  named in the paper does not order the arms that way. The mechanism stays, the
  numbers go.
* Table VI loses the build and break-even columns: the build is a separate run
  (`build_amort.json`), and dividing one run's build by another run's saving is
  not a count. Verification arms, ratios and space stay.

# Changelog

One entry per released tree. The internal archives `v1.2` …
`v1.10` were not published; `v1.0-pvldb20` is `v1.10` with the two scratch files
(`0`, `2`) dropped, the three reference timing outputs restored, the size sweep
re-measured on a corrected instrument (see the first entry), and the publication
furniture added (`docs/`, `CITATION.cff`, CI, `Makefile`).

## v1.0-pvldb20-r12 — 2026-12-13 (the three policies, and what (10) buys)

The paper priced the criterion and both floors but never compared the policies a
deployment can run. It does now, and the answer is negative in the useful
direction: at the replay's median scope of 401 rows, removing the double charge
and allowing the router to skip the probe does not make routing win.

* `exp/policy600.py` composes the recorded arms into three policies -- fixed
  scan, probe then (9), and the scope-only veto of (10) then (9) -- using the
  paper's own tuple (0.2142, 198.8, 3.0 us, floor 1,005) on the nine rotating
  runs. Probe-first costs 1.16x the fixed scan; the veto refuses 430 of the 600
  probes and still costs 1.05x; the band is taken on 65 corrections.
* The same composition at the four published scopes shows where the sign flips:
  1.22x at 197 rows without the veto and 1.00x with it, 0.82x at 44,606 rows and
  d = 0.04, 0.68x at 412,875 rows and the same density.
* Registered as an entry script in `tools/manifest.tsv`, `docs/claim-to-code.md`
  (V-D) and `expected.json` (asserted: 65, 430, 170), so `reproduce.py --no-data`
  checks the composition on every run; `tools/audit.py` accounts for 67 scripts.

## v1.0-pvldb20-r11 — 2026-12-12 (the CMS input list, corrected against a cold run)

The README named the wrong second table. It listed the by-Provider release
(`MUP_PHY_R26_P05_V10_D24_Prov.csv`, 508,819,864 bytes) as the file
`utilization.py` reads, and pointed at the by-Provider file's URL; the code reads
the by-Geography-and-Service release (`MUP_PHY_R26_P05_V10_D24_Geo.csv`,
42,078,094 bytes), whose `National` rows carry `Tot_Srvcs`,
`Tot_Bene_Day_Srvcs` and `Tot_Rndrng_Prvdrs` per code. A reader who followed the
README crashed in `csv` with `field larger than field limit`, which reads as a
broken script rather than a wrong input.

* README: the two files it actually needs, with release codes, byte counts and
  both URLs, and an explicit statement that the by-Provider file is not read.
* `data/fetch.py --cms`: downloads those two releases and refuses one whose byte
  count differs, since the pin is the release code and the size, not a hash.
* `exp/utilization.py`, `exp/empty_cases.py`: `csv.field_size_limit` raised for
  the quoted charge columns, and a wrong table now exits with a sentence naming
  the release it expected instead of a `KeyError` or a `csv` error.
* Both writers now open their output with `newline="\n"`, so `utilization.json`
  hashes the same on Windows and Linux. The shipped copy was regenerated with
  this fix; its bytes are unchanged from the published run.
* Ship `exp/empty_cases.csv` (13 rows) and `manifest.sha256`, which the README
  had been promising: the thirteen certified cases and their slacks, hashed
  together with `exp/utilization.json`, so the arithmetic can be checked without
  the 3.25 GB table.
* Re-derived end to end at the pinned files: `utilization.py` reproduces
  `exp/utilization.json` byte for byte (9,781,673 rows read), `empty_cases.py`
  re-certifies 13 of 98 upward moves, `reproduce.py --no-data` and
  `tools/audit.py` still pass.

## v1.0-pvldb20-r10 — 2026-12-12 (figures redrawn at print size)

A format audit of the built PDF found one defect that is not about wording:
both figures were drawn on a 3.4-inch canvas at 5.5–6.3 pt and then included at
0.28–0.30 column width, so every label landed at 1.1–2.0 pt on the page. ACM's
floor for figure text is 6 pt.

* `exp/fig_ratio.py` and `exp/fig_grid.py` now draw at 2.08 x 0.82 and
  2.08 x 0.92 inches — the size they are printed at (0.62\columnwidth = 150 pt) —
  with 6 pt type, three x ticks, two or three y ticks, and short in-figure labels;
  the facts the labels can no longer carry moved into the captions.
* `exp/fig_ratio.py` also sets `pdf.fonttype = 42`: the PDF backend's default
  Type 3 fonts are rejected by ACM production, and a figure is no exception.
* Regenerating from the released tree reproduces both figures byte-identically.

No measurement, and no number in the paper, changed.

## v1.0-pvldb20-r9 — 2026-12-12 (three comparisons kept apart; no new measurement)

The sixth review found one scoring problem and a list of cheap errors, all in
the writing. Nothing was re-run and no archived number changed; the archive is
re-tagged because `exp/fig_ratio.py` redraws Fig. 2.

* **The three comparisons now have three names.** Sec. 5 opens on the selector
  probing the count and evaluating (9), the probe being common to both branches;
  the pre-probe veto is named as the other comparison, (10) against
  no-probe recomputation, which needs `n` alone and can only refuse; the batch
  walkthrough says at the criterion that the probe is already paid and (9)
  prices execution only. Sec. 6.1 attributes the 1,005-row floor to (10) with the
  3.0 us probe charged, and 594 to (9); Table 2's routed row stays labelled as a
  pre-fix archived measurement, with 28/600 re-decided offline.
* **10/426 is stated as a verification-only pass.** An aggregate upper bound on
  the candidate count is not a price for locating the index range. The paragraph
  now says 10 of 426 pass the calibrated criterion (9), 416 are inconclusive,
  none is refused, and only the empty-band certificate (11) avoids the range
  lookup. The same sentence appears in Sec. 1.
* **The cap band is a half-open interval on the right side.** `[900, 1000)` read
  as caps is `(900, 1000]` (equivalently `[901, 1001)`), and the fixed `r2` is
  said to apply only to the claim carrying its item code, so the reader can see
  why 960 has support and 950 does not.
* **Fig. 2 says what it is.** The in-figure note is `fitted crossing at this
  density`; the axis is `generated scope size (claim lines, log scale)`; the
  beneficiary-day derivation stays in the caption, where the caption also says
  the marks are model values, not an observed first crossing.
* **Dropped and renamed.** The 0.19 us-per-claim-line sentence is gone: 19.2 us
  per correction over a 1%-of-rules batch does not convert into a per-row cost.
  "The same five stages at the published sizes" is now "Matched verification at
  the published-size scopes", since Fig. 2 and Table 6 charge neither the probe
  nor maintenance. Sec. 6.1's 44,606 prediction uses the order-controlled tuple,
  `k = 8,163` and `dp = 127` against `kappa*n = 9,546`.
* **Counts and provenance.** 81.0% is the median held-out process and 82.3% the
  pooled rate over 13,800 decisions. The 98 upward moves are split 13 certified
  empty / 23 inside-on-the-mean / 27 undecided by the aggregate / 35 on codes
  this release does not carry, which sums to 98. The published extract is
  described as stratified by place of service and summed by script, with the
  certificates covering only groups both published and matched. Sec. 7 says
  "three aggregate-derived timing cases"; the 394-row example now refuses on the
  fixed charge alone (budget already -43) before `k` is read, with 182 > 84 as
  the supplementary point.
* **Internal tuple note.** `exp/masked_pipeline.py` still carries the recorded
  `dp = 198.8` so that its archived output stays reproducible; recomputing the
  flags with the order-controlled 127 changes no cell (nearest margin, at
  n = 6,969: 1,402 vs 1,492.6).

Verified before tagging: `reproduce.py --no-data` exits 0 with 11 of 11
witnesses and eight asserted files `ok`; `tests/test_cap_endpoint.py` passes;
`tools/audit.py` reports no orphan or unlisted script.

## v1.0-pvldb20-r8 — 2026-12-12 (endpoints, provenance, and one baseline that flips)

The fifth review named four things that had to be settled before submission and
three that were cheap. All seven are here; no new measurement was run.

* **The cap endpoint is stated, and tested.** A MUE rule is published as
  `units <= C`; the paper's flip condition is `x >= theta`. On the integer axis
  these agree exactly under `theta = C + 1`, which is now said once in Sec. 2.1
  and once in Sec. 6.3, and `tests/test_cap_endpoint.py` checks a store whose
  units run through `C` and `C + 1` from both sides: the scan and the band agree
  on the same flip set, a line at exactly `C` is in neither, and reading theta as
  `C` would add a record at the old cap (the counterfactual is in
  `exp/out/cap_endpoint.json`). MAI-1 rules are judged per claim line; MAI-2/3
  rules are judged on date-of-service aggregates and enter only as a source of
  threshold movement, which the paper now says.
* **Fitted floors and measured crossings are kept apart.** 594 and 1,005 are one
  order-controlled tuple's derived floors; the abstract no longer presents them
  as bounds on execution, `n* = 4,097` is labelled a model crossing at the stated
  density, and "safe in sign" is gone---the one-store grid over-admits on 14
  cells, two of them outside the +-20% tie band. At `n = 394` the paper now says
  that `kappa n = 84` is a gross budget and that net of `dp = 127` it is negative.
* **Table 2 says what it measured.** The caption gives the correction rate's
  denominator (1% of the rule set per batch, ~10 of 10^3 rules, 60 batches) and
  states that the routed row is an archived measurement under the pre-fix rule,
  not re-timed, with 28 of the 600 corrections moving under the corrected one.
* **Provenance.** The abstract counts 27 public rule files including six observed
  MUE releases; the three zero-flip timings are described as stores built from
  published (S, B) columns, the aggregate deciding emptiness; and the two CMS
  columns are named in Sec. 6.5. The README pins the 3.25 GB CY2024 release by
  dataset resource, release code and byte size, with the two columns used and the
  reason `Tot_Benes` is not one of them.
* **Title and abstract.** "A Scope-Aware Benchmark" replaces "Measured Floor".
  The abstract leads with the baseline that flips the decision.
* **Page limit** still holds: body and acknowledgements end on p12, references
  run from p12 onto p13.

## v1.0-pvldb20-r7b — 2026-12-11 (the code was still choosing with Eq. (10))

`certis.py` applied the probe-inclusive form after probing: `k + DP < KAPPA*n`
with `DP = 316`, which is Eq. (10), although the paper had just been changed to
say Eq. (9). The selector is now `k + P_POST < KAPPA*n` with `P_POST = DP`
(verification only). Consequences, all recorded here:

* 28 of the 600 archived corrections change branch (band 172 vs 144). The paper
  states this in the ablation and labels Table 2's adaptive row the conservative
  variant; that run predates the fix and is not re-timed.
* `CALIB` now holds both records and `CERTIS_RECORD=recorded|order-controlled`
  (default order-controlled) selects one; kappa, Delta-p, probe rows, both
  floors and the veto all derive from it. No constant is typed twice.
* `exp/out/synth_e2e.json` and the matching `expected.json` block were
  re-recorded under the corrected selector (routed band/recompute 2 / 80,
  above-floor 2 / 9, flips unchanged at 6,342). `reproduce.py --no-data` passes.

## v1.0-pvldb20-r7 — 2026-12-11 (a fourth review: one record through everything)

No new measurement. The thresholds, the census and one table row were recomputed
from records already in the archive, and 959 was retired.

* **959 retired.** It was the per-record median from the 14-run normalisation in
  `exp/alt600.py`, read against a 23-run tuple. The abstract now quotes 594
  (verification only) and 1,005 (probe charged); nothing in the paper uses a
  threshold that is not one tuple's.
* **Census recounted.** `exp/out/tuples.json` -> `census_600`: 430 at or below
  1,005, 401 at or below 594, 170 and 199 above. The 427/173 pair is retired with
  the 959 it was computed at. The text keeps the retrospective classification.
* **Table 5 is verification-only.** Caption corrected; the CERTIS row's k* moves
  from -121 (which used 959) to -43 = 0.214(394-594). The probe-inclusive floor
  stays in Table 4.
* **Eq. (9) in the algorithm.** `s4_certis.tex` cited Eq. (10) twice for the
  selector; both cite Eq. (9) now.
* **Theorem 4.7:** `M = |A_r|` throughout part (c), proof and corollary; `m`
  reserved for `|N_r|`; part (b)'s jump language corrected.
* **Fig. 2:** the marks are attributed to the order-controlled record; the text
  no longer claims one crossing.
* **Def. 4.2:** the subset claim is for parameter moves.
* Body and acknowledgements end on p12; references on p13; abstract 250 words.

## v1.0-pvldb20-r6 — 2026-12-11 (a third review: cost tuples, one build accounting, page limit)

No new measurement. Two tables were rebuilt from records the archive already held,
one script changed its reduction, and the build figure of r4 is withdrawn.

* **Two calibration tuples, printed (Table 4).** `exp/out/tuples.json` is new: the
  recorded scan-first tuple (14.8 / 19.9 us, 11.3 / 25.6 ns -> kappa 0.441, Delta-p
  199, floors 451 / 717) and the order-controlled tuple over 23 runs (12.17 / 16.52
  us, 7.31 / 34.11 ns -> kappa 0.214, Delta-p 127, floors 594 / 1,005), each with its
  own accounting. The "three floors from one tuple" sentence is deleted; 959 is
  labelled as the descriptive median of the per-record floors.
* **The 77.0 us / 25.3-correction break-even is withdrawn.** That figure came from
  `exp/bigscope.json`, the bare kernel with the mask and override disabled, and was
  being read next to Fig. 2, which is the masked pipeline. `exp/fig_ratio.py` now
  reduces one run once (`median(tB)/median(tR)`) and emits `tR_us`, `tB_us`,
  `saving_us`; Table 6 takes its two arms from that, and the build column from
  `exp/build_amort.json`: the band wins at 6,969 rows by 3.4 us and at 44,606 by
  12.0 us (83 and 162 corrections to break even); at 412,875 rows and at 197 rows the
  difference is a loss or below the floor, so no count repays.
* **Eq. (9) and Eq. (10) are separated in words.** (9) is the post-probe choice, with
  Q cancelling; (10) is a pre-probe veto rule, and the paper no longer treats it as a
  selection rule.
* **The 427 count is a retrospective classification.** The text says at the point of
  use that Table II does not run with that veto enabled.
* **Thm. 4.7 and notation.** `M = |A_r|` with the normalization scope named apart;
  the single-rule contract carries its condition; `V_r` -> `S_r`; the pending
  interval is the half-open `[theta-, theta+)` in O(1).
* **Page limit.** Body and acknowledgements end on page 12; page 13 is references.

## v1.0-pvldb20-r4 — 2026-12-11 (a second review: cost accounting, units, and the page limit)

The r4 revision closes the second review's consistency findings. No measurement
was re-run; four numbers the archive already held are now quoted in the text, one
table was added, and one script prints a summary it had been computing.

* **One accounting for the build.** Table 6 (build, space, break-even) is new and
  `exp/build_amort.py` supplies every cell: 24 B/row throughout, 20.6 us at n = 197,
  280.7 us at 6,969, 1,949.9 us at 44,606 (43.7 ns/row) with a 77.0 us
  per-correction saving repaid after 25.3 corrections, 27,512.6 us at 412,875. The
  matched condition is now stated in the text: one store, one layout, the build
  rule of §6.1, verification only, probe excluded, maintenance charged separately,
  and 25.3 a point estimate rather than a confidence bound. Space grows with the
  index, not with n, which is why `exp/build_amort.py` reports it per row.
* **The zero-output claim is scoped to a regime.** The generated flip-dense replay
  characterizes one regime, not a universal upper bound: the empty band costs 6.0 us
  against 16.1, the nonempty fully masked correction 80.6/85.8 us against 66.5/170.8.
  §6.5 reports the two mechanisms apart (`exp/zero_output.py`, unchanged).
* **The scope census behind the veto sentence.** The 600 corrections run from 272 to
  5,731 rows: 427 at or below the floor n0 = 959, 173 above it. The sentence that
  claimed every cell sat below the floor is gone; the median does, and 173 do not.
* **LOPO reports macro and pooled.** `exp/lopo.py` now prints and stores
  `lopo_agree_pooled` (82.3% over 13,800 decisions), `lopo_agree_macro` and
  `n_decisions`, alongside the per-process range 77.8-88.7 and the 81.0% median.
* **Figure 2's axis.** The caption now says the published per-code populations are
  beneficiary-days used as numerical sizes for generated claim-line scopes; the
  line counts are not observed.
* **Reproduction scope, stated precisely.** `--no-data` reproduces the
  corpus-independent experiments; corpus-derived counts need the fetched public
  files; `--synthetic` reproduces the generated-workload experiments. The README,
  this entry and the manuscript's acknowledgments now say the same thing.
* **The page limit.** Body and acknowledgments end on page 12; page 13 carries
  references only, as PVLDB requires. Nothing was set in a smaller size to achieve
  it: the duplicated ceiling claim, the routing paragraph that repeated §6.5, and
  the development history of the old veto counts were deleted.

## v1.0-pvldb20-r3 — 2026-12-11 (probe accounting, one unit, and five analyses over records already here)

The r3 revision answers the review's cost-model objections without re-running a
duel. One accounting for the probe, one unit for the candidate count, and five
analyses over records the archive already carried; every number quoted in the
manuscript is either unchanged or reproduced here.

* **The probe is a position, not a term in path R.** Eq. (8) charges $Q$ to no
  path; the criterion is stated three times — verification (probe-free), a fixed
  band that pays the probe, and a router that pays it before choosing, where it
  cancels. Three floors follow from one tuple: 547 rows from the probe, 930 from
  the fixed costs (the medians report 959), 1,477 from a router. `exp/cost_model.py`
  is unchanged; the derivation is spelled out in `docs/claim-to-code.md`.
* **One unit for the candidate count.** `exp/units_bound.py` replaces the day-level
  ceiling `min(N, S/l)` with the line-level `floor(S/l)` against the conservative
  denominator `N`: the day-level ceiling saturates on 291 of the 426 in-regime
  moves, the line-level one exceeds the day count on 266, and every certificate
  holds — 10 certified, 416 silent, 0 refused.
* **Two grids scored apart, with regret.** `exp/grid_regret.py`: beyond the tie
  band on the 24-cell grid, 14 of 15 agree with one false refusal and no false
  admission (86.5 us of regret); on the 70-cell single-store grid, 14 false
  admissions, 2 of them outside ±20%, 2.08 ms of regret. The manuscript now
  reports the time each wrong decision costs, not agreement alone.
* **Leave-one-process-out.** `exp/lopo.py` fits the tuple on 22 of the 23 recorded
  processes and scores the 23rd: median 81.0% (77.8–88.7) over 13,800 decisions,
  1,090 false admissions and 1,348 false refusals, 17.1 ms of extra time — 5.6% of
  the summed scope recompute, 4.6 us at the median misroute. The within-run figure
  is reported as a calibrated replay agreement, not as held-out accuracy.
* **Zero output is two regimes.** `exp/zero_output.py` separates an empty band
  (6.0 us against a 16.1 us scan on a 44,606-row scope) from a nonempty, fully
  masked band (80.6 us against 66.5), which a flip-dense replay cannot.
* **What the copy costs.** `exp/build_amort.py`: 44 ns and 24 bytes per row,
  1.9 ms and 1.1 MB at 44,606 rows, repaid after 25 corrections at the one
  published size where the band wins, and never at the other three.
* **Two tables left the manuscript** and their numbers moved into the text: the
  cross-denominator external comparison (formerly Tab. VI) and the 24-cell case
  list. Table numbering is I ledger, II end-to-end, III correction families,
  IV fittings; no number changed with the move.

## v1.0-pvldb20-r2 — 2026-12-07 (two wrong statements removed, and the numbers that followed them)

A reading of the proofs found two places where the paper asserted more than the
argument carries. Both are corrected here, and the affected numbers recomputed
from data already in the archive; nothing else moved.

* **Prop. 1 equated the band with the support change.** It read
  $\Delta=\{t:e_r(t)\text{ changes}\}=\Band_r$, so $|\Delta|=k_r$. But the
  override conjunct of (1) does not read $\theta$: a member with
  $\eta\wedge\omega_r=1$ stays false whichever way $f_r$ moves. The set whose
  support changes is $S_r=\Band_r\setminus\{\eta\wedge\omega_r=1\}$, a band
  member with no support change stays out of $S_r$, and the emitted verdict
  changes are a subset of $S_r$ again (the multiplicity mask, less dedup). The
  cost claim survives as $\Theta(|S_r|)$ with $|S_r|\le k_r$, so the order is
  unchanged -- but the constant is not free: charging the support write lifts
  $\kappa$ by 4--24% across the twelve cells of `exp/sigma_selfpay.py`, and the
  floor moves with it.
* **The density ceiling was taken at the wrong edge.** `exp/realband.py`
  computed $k\le B\min(1,m/U)$ with $U=\max(\theta_0,\theta_1)$ from a Markov
  step at $U$. Markov at the upper edge bounds the days *at or above* it, and
  every band day is below it, so the step bounds nothing. The sound step is at
  the lower edge, which the band includes: a band day carries at least $l$ units, so $k\le\min(N,S/l)$ with $l=\min(\theta_0,\theta_1)$ --- and for $l=1$ that is $N$, i.e. nothing.
  It is also one-directional -- a ceiling admits, it never refuses.
* **The numbers.** Of the 426 in-regime moves the corrected ceiling has median
  1.00, with 1 on 291 moves and 0.55 at the lower quartile; $K+\Delta p<\kappa N$ certifies retrieval on 10,
  is silent on 416, and refuses none. The earlier "$193$ admitted, $233$
  excluded" was wrong twice over: the exclusion inverted the bound's use, and
  the ceiling itself was invalid. What survives on published aggregates is
  emptiness ($S-N+1<l$ forces $k=0$): four moves of the 426, thirteen of the
  116 of \S V-G.
* **`exp/realband.py --from-json`** recomputes those counts from the stored
  rows ($S$, $N$, the edges) without the 10 GB utilisation release, and the
  shipped `exp/realband.json` now carries the corrected `dens`/`K` fields.
* **Text synced**: the abstract's first finding, \S 1's two sentences, \S V's
  boundary paragraph and \S VII's construct paragraph; the paper is still
  inside 12 body pages, references on 13, acknowledgements on 12.

## v1.0-pvldb20 — 2026-12-07 (a corpus that ships, and a README a committee can use)

The PVLDB Experiment, Analysis & Benchmark track asks for the reproducibility
package at submission, and the previous tree answered a data question with a
pointer: the 27 CMS releases are AMA property and cannot be redistributed, so
`--no-data` was the only path a reviewer without a CPT licence could run, and
it never executed the five stages. Two changes close that:

* **`data/synth/` — a complete instance that ships.** 19,275 claim lines, 9,000
  groups, 200 codes, 24 cap rules, 36 pairs, 86 corrections, 606 KB of CSV,
  generated from seed 20261207 by `data/synth/make_corpus.py`. No CMS record,
  no CPT descriptor, no beneficiary data. It is a shape and not a sample: the
  population is skewed enough that 12 of 64 cap scopes sit above the 716-row
  guard and 52 below it, and the override flag is present so the band stays a
  superset.
* **`exp/synth_e2e.py` — the five stages, end to end, on that corpus.** Asserts
  Δ-completeness against full recomputation rather than timing anything: 6,342
  flips, 0 missed, 0 extra, 8 of the 12 above-floor scopes routed to the band,
  74 to the scope and 4 to the aggregate. `expected.json` pins the counts; a
  green run prints `OK: every flip reproduced, none invented`. Under a second,
  numpy only.
* **`reproduce.py --synthetic`**, and the same block inside `--no-data`, so the
  corpus-free path now covers the pipeline and not only the arithmetic.
* **README: what each step costs and what it prints.** A table of command,
  dependency, wall-clock on the reference box (6c/12t Zen3, 15.4 GB, Windows
  11, CPython 3.13) and the line a green run ends with; hardware minimums
  stated once, in one place.
* **Two manifest defects fixed while adding a row.** `tools/manifest_src.py`,
  the documented way to regenerate `manifest.tsv`, no longer reproduced the
  shipped table: `exp/fig_grid.py` and `exp/scope_vs_D.py` had rows in the TSV
  and none in ROWS, and `exp/same_store.py` was `provenance` in ROWS though
  `reproduce.py` calls it. Regenerating now yields the same 60-row table the
  audit reads, and `python tools/audit.py` reports `audit clean`.

The release name on the front page of the README was stale (`v1.0-pvldb20`); it
now names the tag the paper prints. No measured number changed.

## paper v8 (EAB track) — 2026-11-07 (same tree, 14-point revision, back inside 12 body pages)

The manuscript is rebuilt against the fourteen-point punch list and the
page rule of the call (12 pages excluding references and the AI acknowledgement). It is
now 13 pages total with the body ending exactly at the bottom of page 12 and
REFERENCES opening page 13; zero overfull boxes.

* **Routing table restored with real numbers.** `tab:routing` reports, for
  the 3,000-correction replay stream, what the criterion admits under both
  calibration protocols and both accountings (recorded fixed 503--833 /
  post-probe 1,430--2,979; alternating fixed 375 / post-probe 617), computed
  from `exp/duel_big/duel_big_run1.json` and the tuples of
  `exp/kappa_runs.json` -- labelled as arithmetic on a stored stream, not an
  execution record. The withdrawn "600 rejected" reading stays withdrawn.
* **Def. 3 unifies the two scope lengths** ($n=|S_c|$, $m=|N_r|$) and the
  override flag is written $\eta(t)$ throughout.
* **The second microarchitecture keeps its rows** in Table III (16.45 /
  22.25 us, ratios against each box's own path R) and its own paragraph,
  scoped to direction-of-comparison replication.
* **Selector overhead stated as a point estimate**: 4.59 us, 12.1% of the
  mean scope-recompute cost on the merged replay, with guard variants
  separated from a complete pre-probe scope-veto.
* **Two correctness defects fixed beyond the list**: a dangling `\S\ref
  {sec:artifact}` now points at `docs/claim-to-code.md`, and the cited
  `reproduce.py --matrix` flag, which does not exist, is replaced by the
  script's actual contract (run every block in order, exit non-zero on the
  first mismatch).
* **Compression for the page rule**: the standalone findings section, the
  phase figure and two regime/example tables are gone (their numbers live in
  §I and §V prose), the display-page stretch is removed, and `reproduce.py
  --no-data` still holds every assertion.

## paper v5 (EAB track) — 2026-11-07 (same tree, resubmitted manuscript)

The manuscript is rebuilt for the EAB track: 13 pages, of which 12
are body. Two cells that v21 could only predict are now measured, and one
sentence that cited a number no file in this tree produces is gone.

* **Table V's denominator is a measurement.** `exp/path_r_h2h/` times path R
  on the exact instance `exp/ivm_h2h/mkdata.py` builds (2e6 rows, 5410
  groups, seed 20261105, 436-row largest scope): 9.5 us warm, 10.5 us cold,
  against a band of 13.7 / 15.4 us. The v21 caption predicted 19.7 us by
  extrapolating a fit whose smallest abscissa is 512 rows; the instance is
  below that range, so the extrapolation was about 2x high. Every ratio in
  Table V is recomputed against the measured value: 1,926x, 1.6e5x, 14.4x,
  16.1x, 1.0x, 1.44x. The old 7.0x is gone.
* **A sentence in §VII is withdrawn, not revised.** It read "the python loop
  measures the band 1.67x faster". No file in this tree produces 1.67, and
  it contradicted Table V's 1.44x *slower* on the same page pair. It is now
  the 5% refusal at the calibration point plus a statement that the two
  rulers part only on the task.
* **§II-A is new and opens the design section**: a four-level evidence
  contract (measured on the task / off the task / derived / reference), and
  every one of the eight table and figure captions opens with its grade.
* **The address is behind a flag again.** §II-D says the artifact travels
  with the submission; `\ifartifactset` puts the URL in once `set_url.py`
  fills it. `make check` no longer gates on the placeholder -- an empty
  placeholder before a tag is the normal state and must not read as a
  failed reproduction. The new `make release` gates on it.
* **`paper/` is v5**: nine `\input` sections (s1, s2_bench, s2_model,
  s3_boundary, s4_certis, s5_eval, s5_findings, s7_threats, s6_tail) and
  fig_phase.pdf. The v21 tree had six sections and no figure file.
* **`certis.py` now ships at the tree root.** `exp/path_r_h2h/` and
  `exp/cross_machine.py` import it; without it Table V's denominator was a
  measurement no reviewer could repeat. `CERTIS_PROTO` overrides the location
  but is no longer required, so both scripts run from a clean checkout. The
  surrounding application -- ingestion and the query surface -- is still not
  shipped; see `docs/claim-to-code.md`.
* **`exp/cross_machine.py`** rebuilds Table V's denominator from a seed on
  any machine and prints that host's constants, so a second microarchitecture
  costs one command rather than a new experiment.

## paper v21 — 2026-11-06 (same tree, revised manuscript)

The manuscript is revised against a simulated round-2 review; the artifact
tree is unchanged except for `tools/set_url.py`, which now fills both
placeholder mechanisms. Seven changes, all in `paper/`:

* The artifact address is a macro (`\artifactslug`) behind a flag
  (`\ifartifactset`). Until the flag is raised the PDF prints a red
  *[address not yet substituted]* beside the link, so a forgotten substitution
  is visible on the page instead of only on a 404. `tools/set_url.py --check`
  fails while either mechanism is still on placeholder.
* §V-E opens with the criterion divided by the scope, `rho + dp/n < kappa`,
  reports `rho` as a distribution (median 0.337, p95 0.439 over the 600
  corrections; 0.295 / 0.433 over the fitting stream) and states the working
  point `rho = 0.462` against `kappa = 0.441`. A margin rule routes to recompute
  whenever `kappa - (rho + dp/n) < 0.10`.
* §VI separates the three nearest results: [25] takes the amendment as input,
  [26] shows the representation sets the per-tuple cost, bag-semantics IVM keeps
  the view and pays `sigma`. Previously the first two shared one clause.
* The metadata veto is implemented and the 600 corrections re-run:
  `n <= p/kappa = 451` fires on 233 at `|D| = 10^6` (182 at `2.8e6`), the
  surcharge falls from 12–14% single-pass to 2.5% and 5.7%, and the smaller
  cell's interval covers zero (-0.4 to +8.4%). The same paragraph reports that
  the selector's zero band picks come from its constant 0.05 threshold, not the
  workload: routing by the criterion puts the band on 6 of 600 and 66 at the
  larger size without moving p50.
* §V-F says *empty under the CY2024 allocation* wherever the emptiness claim is
  made, including the one place in §II that still said "provably empty", and
  states the year mismatch as a premise.
* Abstract down to 199 words; §I defines `kappa` in one sentence; three
  run-on sentences split.
* Table VIII's python-loop cell and JVM-interpreter cell are refitted in 25
  fresh processes each: `kappa = 0.450` (0.313–0.463) with `k* = 178`
  (123–183), which contains the corpus's 182, so the 5% gap is noise; the
  interpreter is `kappa = 0.695` (0.504–0.760) with `k* = 274` (199–299).

Body still ends inside page 12 (references head on the lower half of page 12,
50 entries run onto page 13), which is what the call's "12 pages excluding
references and the AI acknowledgement" requires.

## v1.0-pvldb20 (paper v20; first public release)

Nothing was published before this tag, so the release ships the paper at v20
rather than v19; §V-A of the paper cites this tag.

* §V-A gains the artifact sentence reviewers look for: the repository URL,
  tag `v1.0-pvldb20`, `reproduce.py --no-data`, and the fetcher — the URL is
  a placeholder slug until `tools/set_url.py` is run, and that command now patches
  the LaTeX source too.
* §V-E's size sweep is replaced with the corrected numbers
  (`kappa` 0.0337 → 0.0276, scan flat to 3%, gather +24%), measured by the
  rewritten `exp/n0_impl/scale.py`; the withdrawn 0.32 tree and its 50 runs stay
  in `exp/n0_impl/legacy_withdrawn/`, so the sweep now agrees with Table VIII's
  numpy row instead of contradicting it by 10x.

Paying for both additions: §V-E's two paragraphs are tightened, the artifact
statement is one clause inside §V-A's Metrics paragraph rather than a paragraph
of its own, float separation drops 2pt, and the conclusion's page carries two
extra baselines. Body still ends inside page 12, which is what the call's "12 pages
excluding references and the AI-generated content acknowledgement" requires.
The acknowledgment keeps its own one-sentence artifact inventory (it is where
the no-redistribution promise belongs); only the URL lives in §V-A.

## paper v19 (superseded before publication)

First assembled tree; it matches paper v19 and differs from v20 only in the two
places the section above lists.

* `docs/claim-to-code.md` — one row per claim: script, output file, asserted or recorded.
* `docs/EXPECTED_OUTPUT.txt` — the `--no-data` transcript on a clean machine, for diffing.
* `exp/cost_model.json`, `exp/ivm.json`, `exp/rank_probe.json` restored: `expected.json`
  records values from them, and the previous tree shipped the scripts without the runs.
* CI runs `reproduce.py --no-data` on Python 3.10 / 3.12 / 3.13, which is the same
  command the README gives a reviewer.
* `CITATION.cff`, `.zenodo.json`, `Makefile`, `.gitattributes` added.
* Two zero-byte files named `0` and `2`, left by a shell redirect, removed.

Verified before tagging: `reproduce.py --no-data` exits 0 — 11 of 11 witnesses,
eight asserted files `ok`, every `recorded` value identical to the reference run.
