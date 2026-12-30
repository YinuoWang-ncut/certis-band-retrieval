# Artifact: *Band Retrieval versus Scope Recompute: Exact Verdict Maintenance under Retroactive Rule Changes* [Experiment, Analysis & Benchmark]

[![reproduce (no corpus)](https://github.com/YinuoWang-ncut/certis-band-retrieval/actions/workflows/reproduce.yml/badge.svg)](https://github.com/YinuoWang-ncut/certis-band-retrieval/actions/workflows/reproduce.yml)

Release record. Paper = `PVLDB20_EAB_BandRetrieval_r93.pdf` (13 pages, references
start on page 13); tree = tag `v1.0-pvldb20-r93`; archive =
`certis_v1.0-pvldb20-r93.zip`, byte count and SHA-256 as printed in
`docs/RELEASE.txt` and in the release page notes, both computed by
`tools/release_record.py` from the same tag that the PDF was built against. Every figure and
table in the paper is generated from this tree by the commands in
`docs/claim-to-code.md`; `python reproduce.py --no-data` re-derives the corpus-free ones.
MIT for the code, not for the CMS data; the synthetic corpus this tree ships is
ours and is released under the same terms as the code. This tag supersedes
`v1.0-pvldb20`, `v1.0-pvldb20-r73`, `v1.0-pvldb20-r74` through
`v1.0-pvldb20-r76`, and `v1.0-pvldb20-r77` through `v1.0-pvldb20-r92`. If
`exp/out/m6_scopes.json` in a copy reports criterion 22/25 or a different interval
than the paper's 25-scope table (20 scored: criterion 18/20, cutoff 18/20,
12/12 fresh,
acc. diff CI [-0.16, +0.08]), that copy predates r71 and is not this release;
`docs/acceptance-map.md` prints the sha256 of the file in this tree so the two
can be compared without running anything.

What r93 changed (r92 cold read, FZ-b: shared FM-1 and FM-2; abstract frozen). FM-1: every "always-scope remains the stronger default" is qualified to the replay decision sets (Table 5); the Conclusion states the fitted form is per-element replay only (n >= 594, k + dp < kappa n; Table 7), that both engines give the band all 12 cells (8/8 nonempty, 4/4 zero-candidate, including 401-row cells) so the boundary is not an engine law, and that always-scope is more accurate and lower-regret on the replay decision sets; Sect. 6.6 adds that the 12-cell engine grid is a transfer check at p50 with durability off on one store, not a workload distribution. FM-2: Table 1 caption prints the order-controlled tuple (c_R = 7.3 ns/row, c_B = 34.1 ns/candidate, F_R = 12.2 us, F_B = 16.5 us, kappa = 0.214, dp = 127; Appendix Table A21) and labels 11.3 ns/row as the recorded protocol; Sect. 4 Path R uses c_R = 7.3 ns/row (11.3 recorded); Table 6 adds pred B/R (0.197 sparse, 1.872 dense) beside meas B/R and states the criterion is a sign/winner classifier, not a latency predictor; Sect. 6.4 changes "matches the stopwatch" to sign/winner agreement on 89.2% of 2,940 verification-only off-task bare-layout kernel cells (sign agreement, not a ratio match), adds the 401-row worked example (predicted 1.68 vs measured 1.23; F_R/c_B = 358 candidates; fixed costs negligible at 412,875 rows; slope gap is an out-of-domain extrapolation from n <= 65,536, a diagnostic not a routing rule); the Conclusion qualifies the 89.2% sentence with verification-only, off-task bare-layout kernel cells. Artifact code and Appendix A are unchanged from r92. Body 13 pages, references p.13, Overfull 0.

What r92 changed (r91 cold read, FZ-b: shared FM-1 and FM-4; abstract frozen). FM-1: Table 7 now includes the free cutoff 0.25 baseline (`band iff k/n < 0.25`; p50, durability off), which agrees on 8/12 cells per engine against 6/12 for the frozen tuple; Sect. 6.6 states that none of the fitted rules exceeds the free cutoff and Sect. 7 records 8/12. New `exp/engine_cutoff_agreement.py` -> `exp/out/engine_cutoff.json` scores both obligation records (SQLite 8/12, PostgreSQL 8/12). FM-4: the name/term table moves to the opening of Sect. 2 and absorbs the process/quarter/path/regret terms; a 401-row, k=17 running example threads Sect. 3.3 -> Sect. 6.4 with the second worked cell removed; Sect. 1 is rewritten to lower number density. FM-3: Sect. 6.5 reports per-ledger rates 13/98, 20/253 and 1/32 and labels the pooled 34/383 descriptive, with no interval; Sect. 1 and Conclusion use the per-ledger rates. FM-2 (appendix): Appendix Table A10 caption replaces the unlabelled (0.22-0.66%) with the 60-batch cluster interval [-0.10, 0.94] and notes the 23-process cluster 0.22-0.64% (appendix PDF rebuilt, 12 pages). Abstract unchanged; body 13 pages, references p.13, Overfull 0.

What r91 changed (r90 cold read, P0-1: second independent public rule workload; abstract frozen). New Table 4 adds USDA FNS SNAP QC FY2024 active cases: 44,891 rows, 490 natural state x household-size scopes, uniform 200% FPL cap, counterfactual BBCE withdrawal to the federal 130% gross-income screen. Frozen definition: main flips require FSGRTEST=0, PURE_PA=0 and CAT_ELIG in {1,2,3}; 4,020 in-band rows, 1,693 flips (3.77% unweighted, 4.12% FYWGT), CAT_ELIG=2-only lower bound 1,451 flips (3.50% FYWGT), 334 above-cap candidates outside the band; natural scopes with n>=50 have 15/189 empty and 34/189 zero-flip; deterministic row-count-matched 401/6,969 subsamples give 8/410 flips (1.78%/6.80% FYWGT). Sect. 3.1, Sect. 6.3 and Sect. 7 (Scope) integrate the workload; to hold 13 pages, equivalent wording was compressed in Sect. 6.3/6.4, Related Work and Conclusion, and table-caption font set to scriptsize. All later tables shift by one: baselines Table 5, six scalars Table 6, instrument Table 7, obligations Table 8. Source: `exp/snapqc_pilot_bbce.py` -> `exp/out/snapqc_pilot_bbce_results.json` and `snapqc_pilot_bbce_scopes.csv` (raw SNAP QC CSV not redistributed). Body 13 pages, references p.13, Overfull 0.

What r90 changed (r89 cold read, user-scoped four fixes; abstract host-qualified). Abstract: the 412,875-row sentence is restricted to replay host T9 and states that a repeat host reverses the three dense cells. Table 5: prints 95% t intervals over the three per-process medians (cluster=process, 60 reps within process; `exp/table5_cluster.py` -> `exp/out/table5_cluster.json`), with all six upper bounds below 1 (max 0.926) and max process-median range 0.023. Eq. (8) adds scope discovery Q_R; Sect. 6.6 adds the Q_R sensitivity on the 401-row and 6,969-row cells (401 flips at 2.48-2.75 us, dense 6,969 at 8.46-19.52 us; `exp/qr_sensitivity.py` -> `exp/out/qr_sensitivity.json`). Table 4 caption states pooled vs median-of-three replay, and its bottom row is labelled net time vs always-R; Table 5 caption prints endpoint/cluster units. Table 7 gains the discovery row. Body 13 pages, references p.13, Overfull 0. (Table numbers in this paragraph predate the r91 insert.)

What r89 changed (r88 cold read, FZ-b target: shared FM-1 and FM-2 to zero; abstract frozen). Reads down: Table 7 "who pays for what" (probe, scan/gather, mask, write-back/COMMIT, build, re-key across the two paths and three obligations); Section 6.1-6.6 each open with a conclusion sentence; Section 1.1 split into a contribution paragraph ordered (i) cost protocol, (ii) empty-band certificate, (iii) criterion-as-diagnostic, followed by a separate diagnostic-evidence paragraph, and Section 1.2 split into three one-finding paragraphs. Contribution ordering is cost protocol first and empty-band certificate second; Section 9 opens with the three conditions for choosing the band (n >= n0, k + dp < kappa n under the host-refitted order-controlled tuple, and not inside an engine). Table numbering is unchanged (the new table is Table 7). Abstract unchanged; body 13 pages, references p.13, Overfull 0.

What r88 changed (r87 FZ-d target: FM-3 + FM-4 + m1-m8 text fixes; abstract frozen). FM-3: Sections 1.2, 6.4 and 9 now attribute the stopwatch agreement to the form (9), with each object's own fitted tuple (Table A23), and mark the 2,940-cell fit as per-layout, verification-only, measured off the task; n0=594 is restricted to the CERTIS order-controlled tuple. FM-4: Table 4 caption states that the frozen tuple is the 23-run order-controlled record fit on these same 23 workers and 600 calibration corrections, so calibration is in-sample, held-out is the later quarter, and LOO refits on the other 22. m1-m8: Table 6 SQLite off 0.51-0.80; 42,111 shipped flips (42,116 archived record); Table 1 5.8-7.4 ns/row; 2.6 us probe labeled replay host T9 and 3.0 us probe labeled order-controlled record; n0=594 qualified to CERTIS tuple; three baseline policies; cache-line admission wording; A24 fit:in gloss. Abstract unchanged; body 13 pages, references p.13, Overfull 0.
What r87 changed (r86 cold read, FZ-b target: shared FM-1 to zero; abstract frozen). Section 1.1 and Section 9 split the anchor sentence so the Table 4 claim carries its own evidence (criterion 86.0 vs always-R 91.0 on calibration), and the 2,940-cell comparison is anchored to Figure 1 and Appendix A.25; both passages and Section 6.5 replace "statistically indistinguishable" with "not statistically distinguishable at this grid size" and state the 6-layout cluster 95% CI -6.7 to +8.7 points and that no equivalence margin was pre-specified. Other fixed-major/minor items (FM-3, FM-4, FM-5, m1-m8) are left for the next round; abstract unchanged.

What r86 changed (r85 cold read, Plan B: abstract frozen). Shared fixable-major cleared in text: FM-1 (same 600 corrections in all 23 workers; 60-batch cluster bootstrap for all LOO intervals; LOO refit-stability; out-of-sample via leave-one-batch-out; A9 14.21% reconciled as 9 workers 485/5,400=9.0% + 14 series 1,476/8,400=17.6%); FM-3 contribution recast as measurement protocol + cost accounting, criterion as diagnostic; FM-4 removed cross-host exact multipliers (only ~16x order of magnitude); FM-5 removed McNemar p, cites cluster intervals; FM-6 defined criterion at first use, split stage-clock sentence, one name table. Abstract unchanged, so FM-2 remains the single residual shared FM (Plan B).

What r85 changed (r84 cold read: readability surgery, accuracy intervals, unit naming). Section 1.1 is rewritten into a task framing, three deliverables with one number each, and one takeaway; Section 1.2 restates three findings in place; Section 2.4 adds a six-row name table (T9, T9-bot, T10, H1--H3, PF, VF). Table 4 adds paired accuracy intervals and defines the 5,400 and 1,800 units; Section 6.4 adds the worker-level interval caveat and a leave-one-batch-out refit (82.35%, 11,364/13,800; `exp/r85_units.py` -> `exp/out/r85_units.json`), and renames leave-one-process-out to leave-one-worker-out; Section 6.6 and the Table 6 caption state the three engine shapes and the two unrun dense shapes. Minor wording fixes: evaluation sets, T9 tuple order, DuckDB archived labels, $|D|$ units for overlay, self-reference in Section 6.4, tuple list.

One row per
claim, with the script and the output it is checked against:
[`docs/claim-to-code.md`](docs/claim-to-code.md). What a green run prints:
[`docs/EXPECTED_OUTPUT.txt`](docs/EXPECTED_OUTPUT.txt).

Everything in the paper that is a number comes from a script here, and
`reproduce.py` re-derives it. Nothing is typed in from a previous run.

The standalone artifact appendix is [`docs/appendix-A.pdf`](docs/appendix-A.pdf)
(source `docs/appendix-A.tex`, 12 pages, Tables A1–A24 plus Sect. A.25): Tables A1–A6 with the controlled-replay and
whole-obligation cells (including the three-arm real-data SDUD timing), the 24-cell calibration grid, the engine-side refit
(`exp/out/engine_refit.json`), and the seven-layout fitting table; Tables A7-A11 add the dev/test grid-search refit, the leave-one-process-out margin bins, calibration and regret CDF, and the seven-NDC SDUD ledger (`exp/m6_ndc_ledger.py` -> `exp/out/m6_ndc_ledger.json`). Tables A18–A20 are the system matrix, bounds and notation moved from the main text; A21 prints the two calibration records; A22 the 12 never-fit SDUD scopes; A23 the two held-out populations; A24 the 25 external scopes; Sect. A.25 collects six prose details moved from the main text.

Reproducing Table 9 (external scopes). `python exp/m6_scopes.py` reads the five
timing inputs in `exp/out` (`e1_dme_boundary.json`, `e1_dme_A4238.json`,
`e1_sdud.json`, `e1_sdud_expanded.json`, `e1_sdud_fresh.json`) and writes
`exp/out/m6_scopes.json` (25 frozen-tuple scopes with per-cell 95% intervals,
DME in-sample refit, the 12-scope fresh set, and the fit column of Table 9:
`fit_sets` / `in_fit` per scope, `n_in_fit` = 15 in the summary). `python exp/p2_1_loo_refit.py`
recomputes the leave-one-process-out column of Table 7 from the 23 replay logs; `python exp/table7_ci.py`
rebuilds the 95% process-bootstrap brackets of Table 7 (2,000 resamples over the 23 processes) and
the 2,940-cell paired difference interval of Sect. 6.4 (`exp/out/table7_ci.json`);`python exp/p1_1_path_b.py` rebuilds the dev/test grid-search refit reported as artifact Table A7. ``python exp/p2_1_calibration.py`` and ``python exp/p2_1_tables.py`` rebuild artifact Tables A8-A10 (margin bins, calibration, regret CDF); ``python exp/p1_4_sgen_boot.py`` rebuilds the 340-cell bootstrap of the second generator. ``python exp/table480_cutoff.py`` rebuilds the 480-cell calibration grid behind the cutoff s = 0.25 (artifact Table A16, `exp/out/grid480.json`). ``python exp/m6_ndc_ledger.py`` rebuilds artifact Table A11, the per-NDC ledger that maps the seven SDUD NDCs of Table 9 onto the 21 cells of Table A5 and the 28 cells of the wider pull.
Two accounting notes (r78). *Net time* in Sect. 6.4 charges the probe only on
decisions the criterion routes to the band: sum T_chosen - sum T_R as a share of
sum T_R is +1.1% on calibration (+0.9% held-out, +0.4% LOO). Deployment routers
that pay the probe on every non-vetoed decision pay, over always-scope, +5.3%
(veto-first) and +16.4% (probe-first) on calibration, +4.6% and +15.5% on the
held-out quarter (`exp/out/heldout_cms.json`, median of runs, summed over
processes). Table 7's leave-one-out counts are those of `exp/out/table7_ci.json`;
the pass logged in `exp/out/p2_1_lopo_calibration.json` prints the criterion at
82.333% (2,438 misroutes, one more than the printed 2,437) and is not the source.

What r84 changed (r83 cold read: 0 fatal, 7 fixable-major, 12 minor).
FM-1/P0-1/P0-2: Sect. 1.1 now gives always-scope's lower regret and higher
accuracy on all three sets first, then the cutoff tie (89.2 vs 88.0, McNemar
p=0.13). The deliverable is the cost accounting, the break-even form and the
empty-band certificate; the one-time build is evaluated as a loss:
exp/index_build_cost.py -> exp/out/index_build_cost.json measures SQLite
CREATE INDEX on 0.29/1.0/2.85/3.25M rows (0.40/1.55/4.44/5.02 s medians) against
sum T_R = 0.307 s for all 13,800 replay decisions (16.3x the whole replay,
317x the 0.0158 s oracle headroom; about 225,000 corrections at the median
22.2 us). On this workload the decision is do-not-build.
FM-2/P0-3: new Table 6 (instrument x crossing and model agreement) and
exp/engine_loo.py -> exp/out/engine_loo.json: frozen tuple agrees 6/12 on each
engine, in-sample refit 5/12 SQLite and 6/12 PostgreSQL, leave-one-cell-out
4/12 and 6/12; the boundary is restricted to the per-element cost instrument.
FM-3: every 412,875-row six-cell win is qualified by replay host T9; the repeat
host reversal sits in the same sentence (Table 5).
FM-4/P0-4: new Table 1 defines the three whole-table objects (full recompute
5.8-7.3 ns/row, streaming scan 0.26 ns/row, cap-edit pass 92.5 us / 0.32 ns/row)
and the one-time build; the overlay sentence names its baseline and k unit.
FM-5: Appendix Table A11 now counts scored-only: 17 scored SDUD -> crit 16,
cut 17; with DME 20 scored -> 18/18 (the four dagger cells are not scored);
exp/m6_ndc_ledger.py and its JSON updated.
FM-6/P0-5: main text has 6 tables (Tables 1-6); the system matrix, bounds,
notation, two calibration records, held-out populations and 25 external scopes
are Appendix Tables A18-A24; §1.4 gives the restatement paragraph and §6 gives
the table terms.
FM-7: regret, process, quarter and the three replay-times dependency are
defined in Sect. 2 and Sect. 6.
Minors m1-m12: A22 lists the 12 never-fit scopes (11/11 scored, 12/12 with one
touching interval); SQLite-on p50 0.958-0.972 and paired median 0.953-0.976 are
both named; Sect. 6.5 opens with 34/383 = 8.9% (13/98, 20/253, 1/32); the
44,606-row "wins or ties" wording is gone; the a_sigma 1.4-1.5 ns vs 0.26 ns/row
gap is explained; the 41/40 overlap is stated; Table 3's warm-tail caption gives
the causal reason for no means; record 1 is marked protocol provenance, record 2
normative; Table A4 carries the numpy rounding footnote; the quarter win rate is
54/600 -> 76/600; the 11.3 ns pointer-chase latency is separated from c_R.
Body: 13 pages, references p.13, Overfull 0, abstract byte-identical; appendix
12 pages, Tables A1-A24, 0 errors, 0 Overfull.

What r83 changed (final acceptance check). Table 11's engine columns now use one
statistic: p50 B/R, the same p50 B/R as Table A17 and the engine paragraph.
The PostgreSQL off column had been read from the paired-median field while the
SQLite columns were p50, so the table mixed two estimators; it now reads 0.669 /
0.825 / 0.559, and the caption states replay T9: paired median, engines: p50 B/R.
The text range follows: 0.51-0.83x off (SQLite 0.508-0.799, PostgreSQL 0.559-0.825)
and 0.96-0.97x on. Documentation only beyond that: the acceptance map headings
for the external-scope table and the six-cell table are back to Table 9 and
Table 10 (they had slipped to 8 and 9), its printed-count note says 18/20, and a
new Table 11 row records the four JSON files and the asserted cells (19 items,
0 missing). Paper unchanged in length: 13 pages, references p.13, Overfull 0;
abstract byte-identical. No new timing was run.

What r82 changed (r81 cold read). FM1: Sect. 1.1 states the deliverable is a
planning boundary and diagnostic, not a routing rule; the positioning paragraph
now carries the three paired differences and the n>=2,000 bucket (criterion net
+0.23% vs always-B +18.5%). FM2: Figure 1 caption points to the engine boundary,
1.1 and 6.6 state the engine 401-row contrast, and a new Table 11 sets the three
matched 401-row shapes beside SQLite (off/on) and PostgreSQL (off). FM3: the unreproducible 20/25 vs 21/25 is gone; Table 9 and the text now agree on
18/20 scored for the frozen tuple and 18/20 for cutoff 0.25. A6534 stays ticked:
the stored row is n=441, k=37, so k+dp=164 > kappa*n=94 predicts scope, and the
measured ratio 1.18 also picks scope. FM4: the external-scope paragraph opens with the transfer-not-separation
scope. FM5: six per-layout held-out accuracies, the 18-cluster and 6-layout
intervals, and in-sample wording for the engine refits. D5: the two dense
passages and the m1 cutoff sentence are rewritten. Minors m1-m10: tag r81,
direction of the paired row, always-scope after 14.1 us, 2.9e5 wording,
(threshold, epsilon) placements. Body 13 pages, refs p.13, Overfull 0;
appendix 9 pages, Overfull 0.

What r81 changed (r80 cold read). FM-1 adds Table 8: the two held-out populations
(2,940 cells vs 13,800 decisions) reconcile cutoff 0.25 at 88.0% and 52.8%, with the
three evaluation objects named in its lower panel (exp/heldout_reconcile.py ->
exp/out/heldout_reconcile.json). FM-2 corrects the 401-row router claim; FM-3 explains
why the two-parameter inequality is a replay-instrument model; FM-4 adds paired
process-cluster regret differences to the last row of Table 7 (exp/table7_ci.py ->
exp/out/table7_ci.json); FM-5 adds a roadmap, plain definitions of n, k, dp, n0 and a
two-population paragraph; 11 minor items (kappa 0.2143318, 0.90x verification-only,
Table A9 Platt in-sample, Theorem 4.7(c) cross-reference, deduplicated r61/r63 refs,
split |D| range, 16.7-million-row store, mean wording, 394-row antecedent) are landed.
Body remains 13 pages with references on p.13, Overfull 0; appendix 9 pages, Overfull 0.

What r80 changed (B1). The full 12-cell SQLite durability-on counterfactual (journal DELETE,
synchronous FULL; 3 processes x 30 paired repetitions per cell, random arm order, checks
passed in all 12) is now surfaced in Sect. 6.6 and as Appendix Table A17: the band remains
ahead at p50 in all 12 cells, B/R 0.72-0.97 against 0.20-0.80 with durability off; the
three 401-row cells move to 0.96-0.97. The underlying record was already shipped as
exp/sqlite_durability.py -> exp/out/sqlite_durability.json; no number changed and no new
experiment was run. Body remains 13 pages with references starting on page 13, Overfull 0;
appendix remains 9 pages, Overfull 0.

What r79 changed. All r78 cold-read items are applied without new measurements: the
non-Medicare form of the task and two recent PVLDB citations (18(4) 2024; 19(11) 2026)
enter Sect. 1; the recomputation-scope paragraph in Sect. 3 and the refit/frozen-tuple
wording in Sect. 6.6 now state their subjects explicitly; Table A3 and Table A6 cap-
tions separate the refit from the frozen tuple and the paired median from the ratio of
medians; Table A1's source paths and Table A12's source are complete; the theorem's
moment relaxation is compressed in the body with the extremal construction in Appen-
dix A; Table 4's batch half-widths move to Appendix A; the two SHA-256 digests are
printed in full in Sect. 6.1; Fig. 1 names instances H1-H3; the host labels of
Table 9 and the 2.6 us probe are explicit; the second generator's five wins are all
sparse; and the artifact statement names Appendix A. Abstract byte-identical; body
ends on page 12, references start page 13, Overfull 0, appendix 9 pages.

One-key reconciliation of the scores (today's Tables 7-8): `python exp/reconcile_tables.py` re-runs `exp/p2_r6_tail.py`, `exp/m6_scopes.py` and `exp/m6_ndc_ledger.py`, recomputes the four size buckets, the four baselines on the three calibration sets (5,400 / 1,800 / 13,800, ties 1 / 3 / 4) and all 25 external scopes from the shipped replay logs, and compares every printed cell (n, k/n, B/R, 95% interval, check / cross / dagger symbols, the five dagger scopes, 20-21 of 25, 18 / 20 scored each and 17 / 20 both, mean excess 1.29% / 1.34%, 11 clusters, the 7-NDC ledger) with `exp/out/paper_tables.json`, the transcription of the submitted PDF. Any moved number is listed and the exit status is 1. It is also a step of `reproduce.py --no-data`.


Table numbers (r78). The paper carries nine numbered tables: 1-2 the system
ledger, 3 notation, 4 end-to-end certification, 5 the matched IVM arms, 6 the two
calibration records, 7 the three baselines per calibration set, 8 the 25 external
scopes (`exp/out/m6_scopes.json`), 9 the six-cell replay table at n = 412,875.
Two summary tables moved into the artifact appendix in r75 and are now
Tables A13 (per-release MUE ledger; `exp/out/p2_r6_tail.json` no longer holds it,
`exp/out/paper_tables.json` does), A14 (criterion net time by scope size, 13,800
leave-one-process-out decisions) and, added in r76, A15 (empty-certificate rate on the
three ledgers: 13/98 = 13.3%, 20/253 = 7.9%, 1/32 = 3.1%; `exp/out/certificate_coverage.json`,
`exp/out/e2_all_mue_filtered.json`, `exp/out/fm1_dme_programme.json`). The 12-cell
whole-obligation tables, the calibration grid, the fittings and the Medicaid
timing live in Appendix Tables A1–A6 of `docs/appendix-A.pdf` (A1 controlled
replay and whole-obligation cells, A2 the 24-cell grid, A3 both engines'
whole-obligation cells, A4 seven bare fittings, A5 Medicaid SDUD, A6 the 28
cells under two accounting regimes; A7 the dev/test refit, A8-A10 the LOO margin bins, calibration and regret CDF, A11 the seven-NDC ledger behind the 25-scope table, A12 the stage split inside SQLite, A13-A14 the two summary tables moved out of the main text, A15 the empty-certificate rate on the three ledgers (Practitioner MUE effective n = 3), A16 the 480-cell calibration grid behind the cutoff s = 0.25 (`exp/table480_cutoff.py` -> `exp/out/grid480.json`), and Sects. A.16-A.17: the two notes moved out of Sect. 6.4 for readability: bucketed net time with the margin calibration, and the worked decisions). Entries written before r70 keep the table
numbers they were written with; read "Table 10" there as "Appendix Table A3"
and "Tab. 9 / second programme" as "Appendix Table A1", and the r73-era
"Table 8 / 9 / 10 / 11" as today's 7 / 8 / A14 / 9.

## Quick start

```bash
python -m pip install -r requirements.txt
python reproduce.py --synthetic   # <1 s: the five stages on the shipped corpus
python reproduce.py --no-data     # 94 s: every corpus-independent number
python exp/reconcile_tables.py   # ~7 s: Tables 8-10 cell by cell
python data/fetch.py              # 27 files, ~250 MB, verifies SHA-256
python reproduce.py               # everything, the corpus blocks included
```

The first two commands need no CMS file at all. `data/synth/` is a complete
instance -- 19,275 claim lines, 9,000 groups, 200 codes, 24 cap rules, 36 pairs
and 86 corrections -- written from one seed by `data/synth/make_corpus.py`, and
carrying none of the CPT-derived tables and none of the beneficiary records the
CMS releases carry. `exp/synth_e2e.py` runs all five stages on it and checks
every flip against full recomputation: 0 missed and 0 extra is the pass
condition, and a green run prints `OK: every flip reproduced, none invented`.

No corpus at hand? `python reproduce.py --no-data` runs the eleven theorem
witnesses, the pipeline on `data/synth`, the six rows of the six-layout table
re-fitted out of stored repetitions, the boundary arithmetic and the decision
line, and re-times every block that does not need the CMS tables — which is
where the paper's claims that could be *wrong* live. The corpus-dependent
checks need the tables. `--synthetic` is that run's corpus block on its own:
the five stages, one second, no download — the first thing to try.

```bash
make verify                   # = make audit + make check
```

`make audit` is the part a reader can check without trusting any measurement:
every script in `exp/` and `tests/` has a row in `tools/manifest.tsv`, that row
agrees with what `reproduce.py` actually calls, every script it calls carries a
claim in `docs/claim-to-code.md`, and no script the manuscript names is missing,
withdrawn or unreachable. It exits non-zero on the first disagreement. Under a
second for the pair; CI runs both on Python 3.10, 3.12 and 3.13.

`docs/acceptance-map.md` is the one-page sheet for a reader who wants to check
the paper against the tree before running anything: for each main table and
figure, the inputs it reads with their SHA-256, the command, the output file,
and whether the check asserts or records. Regenerate it with
`python tools/acceptance_map.py`.

If you already have the tables, skip the download and point at them:

```bash
CERTIS_DATA=/path/to/dir/with/raw/and/mue python reproduce.py
```

## Price your own deployment

The criterion is one inequality, `k + dp < kappa * n`, and it is also a script:

```bash
python exp/scope_calculator.py --n 401 --k 97            # replay's median scope -> scope recompute
python exp/scope_calculator.py --n 44606 --k 8163        # the 44,606-row scope    -> band
python exp/scope_calculator.py --n 2000 --k 300 --kappa 0.214 --dp 127 --json
```

It prints the arm the counts select, the slack against `kappa * n`, and the two
floors `n0 = dp / kappa` and `n0+Q = (dp + Q/c_B) / kappa`. The default tuple
is the order-controlled record of Table 5 (`kappa` 0.214, `dp` 127, `c_B`
34.1 ns, `Q` 3.0 us); `--record recorded` uses the scan-first record, and
`--kappa / --dp` take a deployment's own fit. Counts in, arm and floor out.

## What each step costs, and what you should see

Wall-clock is measured on the reference box the paper's §V describes — 6 cores
/ 12 threads (Zen3), 15.4 GB RAM, 8.1 GB/s streaming, Windows 11, CPython 3.13,
numpy 2.5. Every step exits non-zero on a mismatch; the times are the only
thing in the table that is not pinned.

| step | command | needs | reference box | you should see |
|---|---|---|---|---|
| ledger | `python tools/audit.py` | nothing (stdlib) | 0.1 s | `audit clean -- 82 scripts, every one accounted for` |
| theorem witnesses | `python tests/test_theorems.py` | nothing (stdlib) | 0.1 s | `11 / 11 passed` |
| five stages on the shipped corpus | `python exp/synth_e2e.py` | numpy | 0.7 s | `OK: every flip reproduced, none invented` |
| every corpus-free number | `python reproduce.py --no-data` | numpy, duckdb, matplotlib, pyarrow | 94 s | `all assertions hold`, exit 0 |
| fetch the 27 releases | `python data/fetch.py` | network, ~250 MB | network-bound | 27 SHA-256 lines, each matching `data/manifest.csv` |
| everything | `python reproduce.py` | the 27 files, plus the 3.3 GB utilisation release (`data/fetch.py --cms`) for `utilization.py` and `empty_cases.py` | adds six corpus blocks; the utilisation release dominates | `all assertions hold` |
| six bare layouts, re-timed | `python exp/n0_holdout/n0_holdout.py` | a JDK | ~90 s | the six layouts of §V-C re-measured, not read from the stored file |

No GPU and no cluster: `certis.py` is numpy only, the engine
comparison uses DuckDB and SQLite through the standard library, the second
machine of §V-B was a laptop, and PostgreSQL 16.4 is needed only to re-run
the stored second-engine obligation record `exp/pg_obligation.py`. A JDK is
needed only to re-time the six bare layouts; a Rust toolchain only to rebuild
`exp/ivm_h2h/`. Timings in `expected.json` are `recorded`, never asserted —
only the counts are host-free.


## Cross-machine and scale

One quantity in the paper is a ratio of two per-element times and is therefore
clock-free, which makes it the one a reviewer wants to re-measure somewhere
else: `kappa` in (19). Two things can move it, the table's size and the host,
and neither needs the corpus.

**Size.** `python exp/n0_impl/scale.py` fits both paths at |D| = 1M, 4M and 16M
in one process -- about a minute, numpy only. The paper quotes it for one
claim: how much of the boundary is the warehouse's size. Over that 16x the scan
is flat (0.258, 0.258, 0.266 ns/row) and the gather rises 24% (7.62, 8.34, 9.48
ns/candidate), so `kappa` falls 0.0337 -> 0.0311 -> 0.0276: size is a 1.2x term
in a quantity that moves 1.8x between runs, and it is the gather that carries it.

Those three are medians, not runs. A single fit at 16.7M lands anywhere in
0.007-0.084, and at 4M in 0.017-0.048: the fitted scan slope occasionally comes
back three times its usual value, the same effect that makes the CERTIS error
bar a seven-run span rather than a confidence interval. So every cell is
measured 50 times, each in a fresh process:

    python exp/n0_impl/scale_reps.py 50        # ~60 s, all three cells

`scale_reps.py` appends to `exp/n0_impl/scale_runs/` instead of replacing it,
and reduces every run in that directory into `scale_reps.json`. The shipped file
holds 50 runs per cell; two independent batches agree on the medians to within
0.0006.

**Withdrawn.** The previous version of this cell -- one run per size, `kappa`
0.3218 / 0.3357 / 0.3155, plus a 50-run median of 0.3155 at 16.7M -- is kept in
`exp/n0_impl/legacy_withdrawn/` and is used by no number in the paper. It is
11.5x high, and its flatness was manufactured by the defect rather than
measured: see "Corrections" below.

**Machine.** Those two scripts are the whole cross-machine experiment for this
ratio: nothing to copy over, nothing to download, no corpus, no prototype, no
JDK. On a second host,

    python exp/n0_impl/scale_reps.py 50
    # then compare kappa.median and c_B.median with scale_reps.json

**Move `exp/n0_impl/scale_runs/` aside first.** `scale_reps.py` appends to that
directory and reduces *every* run in it, which is what makes a repeat batch widen
the sample on one host -- and what makes it wrong on a second one: with the 50
shipped runs per cell still there, the reported median is a mixture of the two
hosts and belongs to neither. So `mkdir ..\_box1_runs`, move the three sets of
`*_run*.json` into it, run, send `scale_reps.json` and the new run files, then
put them back and restore `scale_reps.json` -- `git checkout --` it in a clone,
or copy it back if you are working from the zip, which carries no `.git`. This is
the only reading in the paper that is meant to cross machines; nothing else needs
it.

Within one machine the median moves by about 0.001 between batches, so a
difference of 0.003 in `kappa`, or 0.3 ns in `c_B`, is the smallest that reads
as a machine effect; anything smaller is the tail doing what the tail does. The
corpus-side cells are different: `exp/run_duel_big.py` times the prototype
`exp/prototype/w12/run_w12.py` (with `certis.py` at the archive root and
`w8_lib.py` in `exp/prototype/w8` -- all three ship here, and the harness needs
no variable to find them), and the CMS tables must be fetched before any corpus
script runs. Every loader reads `CERTIS_DATA` first, then `data/raw` and
`data/mue`, then the archive root, so an external copy under the layout the
manifest describes runs as-is.

**What the second box returned.** `exp/cross_machine_box2.txt` is the run
summary from an AMD Ryzen 5 8640U (Zen4, six cores, 15.27 GB, Windows 11):
`reproduce.py --no-data` passes all eleven witnesses there, and P0 at n = 436
puts the band at 1.37x warm and 1.43x cold against 1.44x here, with both paths
1.6-1.7x slower in absolute terms. The §V-B table carries that box as two further
rows (16.45 / 22.25 us, 1.35x), and the caption quotes 1.37x: the first is the
quotient of the two medians, the second the median of the three paired ratios,
and the aggregate prints both so they cannot be swapped. What does *not* cross
the gap is any engine arm -- DuckDB, dataflow and Drools were not re-run there,
and no cell in that table compares one box against the other. The bare-layout
`kappa` of `scale_reps.py` was likewise *not* re-measured, so the ratio is
replicated and the kappa column is still one host. `exp/reproduce_box2_record.txt`
is the whole `--no-data` record block from that machine: it is identical to this
one, digit for digit, because the block re-reads the shipped `exp/*.json` rather
than timing anything -- it is a digest, not a measurement.

To make that box a *record* rather than a log, re-run it three times
(`python exp/cross_machine.py --quick --tag box2`, ~1 min each): each run now
writes `exp/cross_machine_box2-rK.json` with K auto-incrementing, so nothing
overwrites, and `python exp/cross_machine.py --merge box2` reduces them into
`exp/table_v_box2.json` plus the two lines §V-B prints. The box did not send
those files back, so what ships is the summary; `--merge` fails loudly rather
than guessing when they are absent.

## What is asserted, and what is not

`expected.json` has two sections, and the split is the honest part.

**`assert`** — deterministic given the tables. Row counts, pair counts, degree
percentiles, the number of distinct MUE caps, how many of the 49 threshold
placements give a zero band, tier sizes, the two band sizes that touch zero and
3,074 edited pairs, the delta-vs-reconstruction agreement (4,249 and 4,146
additions, zero disappeared pairs, 14 end-dated deletions), the 5-of-7 indicator
flips behind the 29% figure, the 31 MUE revisions that the change file cannot
sign, the 116 published cap moves with the 98 empty bands among them, and the
arithmetic that turns four fitted constants into kappa = 0.4414 and n_0 = 716.8 rows,
the rank probe charged (451.3 without it).
These reproduce bit-for-bit on any machine.

Kappa's error bar is *not* in `assert`, and is not a confidence interval. The
bootstrap over one duel run's records gives [0.37, 0.52], but resampling within
a run cannot see the error that dominates -- the large-band gather moving between
53 and 83 us from process to process. Seven independent re-runs of the same
stream in fresh processes put kappa at 0.26-0.46. `exp/run_duel_big.py` is the
harness (it times the shipped `exp/prototype/w12/run_w12.py`; the seven runs
it recorded are in `exp/duel_big/`), and `exp/fit_kappa_runs.py` reduces them
into `exp/kappa_runs.json` -- that reduction needs nothing but the shipped runs.
`exp/bootstrap_kappa.py` is kept, marked superseded, as the record of the
narrower interval and why it was rejected.

**Which kappa is which.** The archive carries three slopes and none of them is a
typo:

* `0.4414` -- the recorded scan-first protocol's fit (`tab:tuples`, printed as
  `0.441`), a sensitivity: `kappa = c_R/c_B` fitted on the 997k-row cell with
  the scan always first. `0.214` is the order-controlled 23-run tuple (the
  paper's normative record), and `0.205` the verification-only fit of
  Sect. 6.4.
* `0.0696` -- `exp/cost_model.json` `derived.kappa`: an internal reduction over the
  generated replay, printed nowhere in the paper, retained because `exp/fit_*.py`
  consume it.
* `0.26-0.46` -- the spread of seven fresh-process re-runs of the same 10^6-line
  stream (`exp/kappa_runs.json`); the paper quotes this range once, in the first
  paragraph of Sect. 6, as the reason counts are asserted and timings are recorded.

**`recorded`** — timings. `cost_model.json`, `ivm.json`, `rank_probe.json` and
`n0_impl/scale.json` are printed next to the paper's values and never asserted,
because they are a property of the host: the paper says so in §V.
`n0_impl/scale_reps.json` is printed the same way, and **it is the file to open
if you are re-measuring kappa on another machine** -- see "Cross-machine and
scale" above. `cost_model.json`'s `derived.kappa` (0.0696) is an
artifact-internal reduction that the paper does not print at all; it read 0.76
until the same predicate was fixed in that file (see Corrections).

The six bare layouts (§V-C) are not in `recorded`. `n0_robust.json` stores all 25 repetitions of
every point, so `fix_boot.py` re-fits the six rows from them without touching a
clock and `reproduce.py` asserts the result; the interval endpoints depend on
the bootstrap seed, which is 11, not the instance seed 20261105.

The `exp/*.json` shipped in the archive are the reference run's outputs, kept so
a reviewer can diff without first fetching 253 MB. `reproduce.py` overwrites
them; `expected.json` — not these — is what the checks read.

## Layout

```
reproduce.py             the entry point; asserts expected.json
expected.json            the golden values, split as above
data/fetch.py            downloads and verifies the 27 CMS files
data/manifest.csv|json   path, URL, byte count, SHA-256, and which script reads each
data/synth/              the instance that ships: claims, rules, pairs and
                         corrections as CSV, plus the seeded generator and
                         synth_meta.json (sizes and SHA-256 of every file)
exp/synth_e2e.py         five stages on data/synth; every flip checked against
                         full recomputation, 0 missed and 0 extra asserted
exp/degree.py            "Setup"  degree, end-dating, modifier distribution
exp/delta.py             "Real correction streams"  published delta vs reconstruction
exp/regime_bc.py         "Real correction streams"  the audit, regimes (b)/(c)
exp/boundary.py          "The boundary"  kappa and n_0 from the fitted constants
exp/cost_model.py        "The boundary"  one-process accounting, the 0.762 of §V-C
exp/rank_probe.py        "The boundary"  fetch/scan ratio (ratio only; see below)
exp/ivm.py               "Baselines"  DuckDB: full, scope, band, and delta = band
exp/ivm_h2h/             "Baselines"  the head-to-head harness (Rust), its recipe
                         (mkdata.py regenerates the 24 MB instance from exp/ivm.py's
                         seed), the three raw runs, and aggregate.py which folds them
exp/path_r_h2h/          "Baselines"  path R on the §V-B instance, timed warm and
                         cold by the same harness; its json is the §V-B denominator,
                         so that column is measured rather than extrapolated
exp/java/CountOracle.java "Baselines"  four count structures, one JVM
exp/run_duel_big.py      "End-to-end certification"  the seven-run harness (see kappa
                         note above; needs CERTIS_PROTO to re-time, or just reduce the
                         shipped exp/duel_big/ with exp/fit_kappa_runs.py)
exp/fit_kappa_runs.py    "End-to-end certification"  reduces the seven runs -> kappa_runs.json
certis.py                the core the two timing scripts import: classify,
                         decide, execute (R scan / B bisect+gather / P
                         refresh), verify. numpy only, ~700 lines, MIT.
                         exp/run_duel_big.py and the two scripts above
                         import it; CERTIS_PROTO overrides the location.
exp/cross_machine.py     the second-machine pass: rebuilds the §V-B denominator from a
                         seed, then prints this host's constants; --merge TAG
                         reduces the r*.json of that tag into the §V-B row
exp/cross_machine_box2.txt  the run summary that box returned (P0: 1.37x warm,
                         1.43x cold, 16.45 / 22.25 us); no r*.json was
                         collected, re-run the script three times for it
exp/bootstrap_kappa.py   superseded: the within-run bootstrap, kept as the record
exp/bootstrap_kappa_check.py  the delta-method cross-check on that interval
exp/run_duel_repeat.py   the discarded 31-sweep repeat route; its record is
                         exp/duel_repeat/duel_rep.json
exp/n0_robust/           the six-configuration n_0 study: n0_robust.py (rebuilds its
                         own claim databases from a seed), fix_boot.py (re-derives the
                         table from the shipped n0_robust.json), N0Bench2.java, and
                         the two reference outputs
exp/n0_impl/             the boundary arithmetic: dline.py, the 1M/4M/16M sweep
                         (scale.py), and the 50-run repetition study of its
                         largest size (scale_16m.py, scale_16m_reps.py)
exp/cheap.py             "The summary, built"  occupancy vs partition summary on the caps
exp/utilization.py       "The summary, built"  the observed population, from CMS's own
                         utilisation release (see the note below the layout)
exp/utilization.json     the reference run of utilization.py -- its ~10 GB input is not
                         redistributed, so this file is the record of §"observed"
docs/claim-to-code.md    one row per claim: script, output, asserted or recorded
docs/EXPECTED_OUTPUT.txt what `--no-data` prints on a clean machine
tools/set_url.py         fills the two repository-url placeholders; --check gates
                         `make release`, not `make check`
tools/audit.py           the ledger: disk vs reproduce.py vs claim-to-code.md;
                         exits non-zero on the first disagreement
tools/manifest.tsv       one row per script: entry | corpus | provenance |
                         legacy | helper, with the reason.  Edit ROWS in
                         tools/manifest_src.py and re-run it, never by hand.
tests/test_theorems.py   T1-T11, one witness per repaired or refuted statement
paper/main.tex            the compile unit: \input's the nine sections below.
                         main.tex + s1_intro.tex ... s7_threats.tex are the
                         source the numbers belong to (draft v5, EAB track:
                         13 pages, 12 of body); figures are TikZ except
                         fig_phase, so pdflatex it twice.  The artifact
                         sentence in §II-D carries a slug behind
                         \ifartifactset, which set_url.py fills.
```

## The eleven witnesses

Each test in `tests/test_theorems.py` does the same thing twice: it builds a
witness on which the *previous* draft's statement is false, then checks the
statement this paper makes on the same witness. That is why the file is evidence
rather than a smoke test. T1 is the one that mattered: one disjunct flipping
does not flip a disjunction, so the band is a candidate set and the flip set is
the band intersected with a support test.

## One modelled object

`cheap.py` reconstructs the claim population, which CMS does not publish: an
MUE cap is by definition the maximum over six months of submitted claims, so
the population is anchored with per-code maximum equal to the published cap and
a Zipf shape below it. Everything that depends on that reconstruction -- 7.4M
rows, 80,326 occupied cells, the 63 of 98 bands a Bloom certifies -- is printed
and **not** asserted; what is asserted is what the cap table fixes on its own:
116 moves, 98 increases, 98 empty bands, 3 probes per rejection at the median
move, and the 0.94 MB cell bound. Re-run with a different seed and the first
three move by a few percent while the asserted five do not move at all.

`exp/utilization.py` is the v9 answer to that model: it takes the population
from CMS's own utilisation release instead of inverting one, and reports, per
move, a decision that follows from the published aggregate alone (necessarily
empty / forced overtake / inside on the mean / undecided). It reads two files
`fetch.py` does not fetch, both from `data.cms.gov`, Medicare Physician & Other
Practitioners, CY2024 (dataset resource `92396110-2aed-4d63-a6a2-5d6207d46a29`):

| CMS release | file | bytes | what the paper takes |
| --- | --- | --- | --- |
| by Provider and Service, `PHY_R26_P05_V10_D24_Prov_Svc` | `PHY_R26_P05_V10_D24_Prov_Svc.csv` | 3,250,282,192 | `Tot_Srvcs` as $S$, `Tot_Bene_Day_Srvcs` as $B$, per (NPI, HCPCS) |
| by Geography and Service, `MUP_PHY_R26_P05_V10_D24_Geo` | `MUP_PHY_R26_P05_V10_D24_Geo.csv` | 42,078,094 | its `National` rows give $S$, $B$ and `Tot_Rndrng_Prvdrs` per code |

The by-Provider release (`MUP_PHY_R26_P05_V10_D24_Prov.csv`, 508,819,864 bytes)
is **not** read: the national rows of the geography release already carry the
provider count, and reading the 3.25 GB table for it would cost an hour to
recover a column that is already summarised. Save the two files above as
`data/cms/mup_phy_2024_prov_svc.csv` and `data/cms/mup_phy_2024_geo.csv`, or run

    python data/fetch.py --cms

which downloads them, checks the byte count against the table, and refuses a
file whose size differs (CMS reissues these under a new release code, so the
pin is the code and the size, not a hash). The two URLs are
`https://data.cms.gov/sites/default/files/2026-05/`
`b5ebab5a-f490-418a-9bce-4b9f31419356/PHY_R26_P05_V10_D24_Prov_Svc.csv` and
`https://data.cms.gov/sites/default/files/2026-05/`
`e534c74b-79b8-4892-8a95-5a17e2dfec9f/MUP_PHY_R26_P05_V10_D24_Geo.csv`.

`Tot_Bene_Day_Srvcs` counts distinct beneficiary/day pairs, so a group's line
count is at least $B$; that is the hypothesis of `exp/empty_cases.py`, and
`Tot_Benes` (distinct beneficiaries) is **not** used, since one beneficiary can
take every unit on one line. Both scripts need the same two tables; neither
needs the by-Provider file.

What is hashed is what we ship: `exp/empty_cases.csv` (the thirteen cases and
their slacks) and `exp/utilization.json` carry SHA-256 in `manifest.sha256`, so
a reader can check our arithmetic without the 3.25 GB file, and re-derive the
counts with it.

A second public programme uses the DME Supplier Services MUE tables and the
CY2024 Medicare DME, Devices & Supplies by Supplier and Service release. The
twelve quarterly MUE ZIPs (2024 Q1--2026 Q4) are on the CMS MUE archive page
`https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits/medicare-ncci-medically-unlikely-edit-mue-archive`
and are saved as `data/dme/dme_<quarter>.zip`. The utilisation file is
`https://data.cms.gov/sites/default/files/2026-07/`
`9213e585-a53b-4728-bd47-5713c80ab2ba/mup_dme_ry26_p05_v10_dy24_suphpr.csv`
(188,599,281 bytes), saved as
`data/dme/mup_dme_ry26_p05_v10_dy24_suphpr.csv`; the script also accepts
per-code JSON rows in `data/dme/api_cache/<CODE>.json` with the same five
columns (`Suplr_NPI`, `HCPCS_Cd`, `Suplr_Rentl_Ind`, `Tot_Suplr_Clms`,
`Tot_Suplr_Srvcs`). It reads `Tot_Suplr_Srvcs` as $S$ and `Tot_Suplr_Clms` as
$K$, sums the rental rows within each (NPI, HCPCS) supplier group, and applies
the same certificate with $K$ replacing $B$: every claim has at least one line,
so $S-K+1<l$ certifies the band empty. The fourteen carried event codes read
20,271 supplier rows; zero MUE values mark no active cap, and the 15
zero-to-positive introductions are counted separately from the 32 edits
between positive caps.

## Two places where the artifact disagrees with a careless reading

**`rank_probe.py` reports a ratio, not a latency.** Running the probe through
CPython prices two interpreter calls per group, not two binary searches; the
compiled figure is 142 ns against the interpreter's 3,851 ns. The paper uses the
compiled figure and says where the 27x went. The ratio (fetch/scan = 17.2) is
the machine-independent part and is the part the argument uses.

**`cost_model.py` does not produce the paper's kappa.** It fits both paths on a
synthetic layout in one process and gets 0.762; the paper's 0.4414 comes from the
end-to-end harness fit (`t_R = 11.3 ns*|sigma| + 14.8 us`, `t_B = 25.6 ns*|B| +
19.9 us`), which `boundary.py` holds and computes from. §V-C quotes both, and
`dline.json` computes the decision threshold under each, because the ratio is
accounting-dependent and reporting one number as if it were the constant was a
defect of the earlier draft.

## The record behind Table 2 (end-to-end, §V-A)

Table 2 is one run and the record ships; no number in it is synthesised from the record.

* **Instance.** 350,000 groups, 1,000 rules, 1% of the rule set corrected per batch
  (about 10 rules), 60 batches, 600 corrections, 996,298 claim lines. Rule topology:
  the 2026 PTP full tables and the 2026 Q2 MUE table as shipped (17,741 codes,
  2,329,847 pairs, 2,637,645 raw rows). The cap/pair/value-relative mix is the one
  `exp/prototype/w12/run_w12.py` draws at `pi_c = 0.01`; the per-batch shares are the
  last column of the paper's table.
* **Selector version.** The routed row is the archived selector, which applies the
  probe-inclusive form *after* probing. It is not the post-probe rule of Eq. (9) and
  not the pre-probe veto of Eq. (10); those are measured on the cap-only replay and
  the paper's caption says so.
* **Record.** `exp/prototype/w12/w12_results.json` — the three cells with
  `n_l = 996298`, `n_corr = 600` (`lat_p50`, `lat_p99`, `missed`, `extra`,
  `flips_total = 42116`, `paths`) — and `exp/prototype/w12/w12_out.txt`, the run's own
  log, one line per arm, including `FULL= 7.26ms` for all three.
* **Summary command.** `python exp/tab2_main.py` reads both, rounds to the precision
  the paper quotes, writes `exp/out/tab2_main.json` and asserts 7,260 / 28.7 / 23.6 /
  27.0 us and 42,116 flips. `python reproduce.py --no-data` calls it.
* **What this record is not.** The empty-band and fully-masked timings of §V-B come
  from a different run (`exp/out/zero_output.json`), and index construction from
  another (`exp/out/build_amort.json`). Neither is a source for Table 2, and neither
  is quoted as a paper number.
* **Re-measuring the cell, not re-reading it.** `python exp/tab2_rerun.py` runs the
  same cell on the reader's machine and writes `exp/out/tab2_rerun.json`. The counts
  travel: 996,298 lines, 600 corrections, 42,111 flips, `missed = extra = 0`, and the
  three policies agreeing on the flip set. The timings do not: this box runs the cell
  at 1.4-1.8 times the record's level, and the paper reports the record's level.
* **Why the count reads 42,111 and not the record's 42,116.** The rule topology
  reached the prototype as a Python set, so the order in which pairs got their rule
  index moved with the hash seed and the flip count drifted by up to 0.05% between
  processes (42,098 to 42,130 over seeds 0, 1, 7 and the default). The shipped tree
  now derives the pair order from the already-sorted `(x, y)` keys, the count is
  42,111 in every process, and the paper prints that. The archive predates the fix and
  keeps its own 42,116; `exp/tab2_main.py` pins both, and no invariant moves between
  them. The gap is 5 flips out of 42,111, or 0.012%.

### The lossy band in a production engine (Sect. 6.2)

`exp/brin_same_instance.py` prices the one published band index: PostgreSQL 16.4
BRIN, page-level min/max, i.e. band retrieval with false positives. Three tables
hold identical rows in `(code, units)` order -- `(code)` index (path R),
`(code, units)` b-tree (exact band), BRIN (lossy band) -- and the script refuses
to report a BRIN cell whose plan did not read the BRIN index, because with the
code b-tree present the planner never chooses it.

It needs a local PostgreSQL 16 and two CSVs the reader supplies (claim lines and
the published caps); neither is redistributed. `reproduce.py --no-data` does not
call it. The numbers in the paper's sentence come from a 2,848,615-row instance
with 600 cap corrections.

## Data

27 files, all from `cms.gov`, fetched 2026-11-03/04: 16 PTP full-table shards
(2026 Q3 and Q4, practitioner and hospital), 4 PTP quarterly delta bundles, 6
MUE quarterly tables (2025 Q1 through 2026 Q4), and 1 MUE delta bundle.

They are not redistributed: the CPT-derived tables are AMA property and CMS
distributes them under its own terms. `manifest.csv` is the contract — if a
re-fetched file's SHA-256 differs, CMS has reissued it, and the counts will move.

**What ships instead.** `data/synth/` is 606 KB of CSV — 19,275 claim lines,
9,000 groups, 200 codes, 24 cap rules, 36 pairs, 86 corrections — plus
`make_corpus.py`, the generator that wrote it from seed 20261207, and
`synth_meta.json`, which carries the byte count and SHA-256 of each file. It
holds no CMS record, no CPT descriptor and no beneficiary data: the codes are
integers, the amounts are drawn from a log-normal, and the units from a per-code
Poisson. It is a shape, not a sample, and `exp/synth_e2e.py` is the run that uses
it. Re-running `make_corpus.py` rewrites the instance; the shipped CSVs, not the
seed, are what the asserted numbers belong to.

## Licence

MIT for the code. Not for the CMS data. The synthetic corpus is generated by
`data/synth/make_corpus.py` from no third-party material and is released under
the code's terms. See `LICENSE`.

## Corrections (superseding `exp/n0_robust`)

The six-layout table (§V-C in the current draft; Table VII in the v18
draft this archive shipped with) is computed from `exp/n0_holdout/`, not from
`exp/n0_robust/`. The
earlier measurement had three defects, all of which pushed `kappa` toward 1:

1. **Scan origin.** The Python backends timed `v[LOFF:LOFF+n]`, where `LOFF`
   is the midpoint of the table; `N0Bench2.java` timed `v[0:n]`. The JVM table
   is sorted by value and stored `v[0] = 0`, so the predicate passed on zero of
   65,536 rows (26,176 on the Python side). The Java arm carried no count
   assertion; the corrected `N0Bench3.java` aborts on any mismatch.
2. **Band construction.** `np.sort(choice(N, 8192))` takes the k smallest
   identifiers when sliced, so for k <= 4096 no candidate was in the band at
   all (pass rate 0%; 50% only at k = 8192). `n0_holdout` draws candidates from
   the band and keeps them unsorted.
3. **Predicate.** `~((m == 1) & (OMEGA == 1))` is semantically identical to
   `~(m == 1)` at `OMEGA = 1` but costs 4.19 against 1.16 ns/row. The penalty
   is ~2.5 ns per element: 3.6x on a scan that costs 0.3-1.2 ns/row, and 7% on
   a gather that costs ~8 ns per candidate, which is what compressed the ratio.

Effect on the six bare layouts, `kappa` old -> new: numpy 0.329 -> 0.030,
python loop 0.541 -> 0.440, sqlite 0.157 -> 0.122, JVM C2 0.149 -> 1.636,
JVM C1 0.945 -> 1.723, interpreter 0.813 -> 0.580. The split stays 3-3, the
membership does not: the python loop leaves the band side (k* = 174 against
k = 182) and JVM C2 joins it.

`n0_robust/` is kept so the change can be inspected; it is no longer on the
`reproduce.py` path.

**The same two defects, in two other files (2026-11-06).** `exp/n0_impl/scale.py`
and `exp/cost_model.py` still carried correction 3's conjunction, and `scale.py`
carried correction 2's band as well. In `scale.py` the excess (2.78 ns/row)
dominated a 0.26 ns/row scan -- 11x, not the 3.6x that correction 3 estimated
from a slower backend -- and, being a constant, it flat-lined `c_R` across |D|,
which is the one thing that script existed to test; its band arm gathered from a
cache-resident prefix and returned zero rows, so it timed rows a band cannot
return (pass rate 0 of 4096). Both are fixed, and the withdrawn tree with its 50
runs is in `exp/n0_impl/legacy_withdrawn/`. The number the paper took from it
(0.32 in §V-E) was 11.5x high and contradicted this paper's own six-layout numbers,
whose numpy row is 0.030; the corrected sweep gives 0.0337 / 0.0311 / 0.0276, so
the sweep now agrees with the table instead of contradicting it. `cost_model.py`
is fixed too: `derived.kappa` 0.76 -> 0.0696, a reduction the paper never
printed.

## v18 presentation revision

The claims were re-scoped without changing any measured number. Title moved from
"when retrieval loses" to "pricing band retrieval"; the abstract makes the sign of
the criterion the subject and the corpus loss a clause; contribution 4 and the
scope section were rewritten so the inequality leads; the conclusion closes on
the criterion rather than on the negative. One figure was added (Fig. 1, band vs.
ripple set) and the probe table was folded into the prose it duplicated. A
portability paragraph in V-E states the three measurement steps.

Title second pass: "One Inequality Prices Band Retrieval against Scope Recompute",
so the criterion is the subject of the sentence and the recompute is its object.
A third figure (Fig. 3) plots the six bare-layout thresholds `k*` against the
`k = 182` the corpus requires, one dot per layout with a bar for the three
further instances; the line cuts the six three and three. No number changed in
this pass.

Theorem 5(c) revised (reviewer point): the clause no longer argues from a two-row
counterexample. It now states the sharp bound, sup k = Sigma * min{1, (mean - v1)/
(theta0 - v1), (vP - mean)/(vP - theta1)}, reached by a two-atom extremal
distribution, so no bound from (|delta|, Sigma, R, mean) comes in under it and the
trivial k <= Sigma is all that remains when the mean sits inside the band. Proof by
the two-moment linear programme. No measured number changed; the end-to-end table (§V-A), the
criterion and the artifact scripts are untouched. **This statement is narrowed in
v19**: the bound is now presented as a relaxation over distributions sharing the
same first two moments, not as the exact maximum candidate count of a finite
database, and the sharpness language is withdrawn. See *v19 restructuring* below.

## v19 restructuring

The paper was rebuilt around the decision it actually supports. **No measured
number changed**: every figure, every table entry and every cost here is the same
run as in v18. What changed is what each number is allowed to claim.

*Title and abstract.* Now *Choosing between Band Retrieval and Scope Recompute for
Retroactive Rule Evaluation*. The abstract is organised as problem, three
findings, evidence, implications: the wrong comparison object (band against table
against scope), candidates are not flips, and probe plus representation move the
sign. The single inequality survives as the instrument, not as the contribution.

*Theorem 2 (candidate coverage).* The one width `delta` that mixed two corrections
is split. Holding the mean fixed and moving the threshold gives
`w = abar_l |dlambda|`; holding the tier fixed and editing one amount gives
`w = lambda |da| / n_l`, and that edited row joins the candidate set on its own.
Both cases stay covered; the second is what makes "the band is not the flip set"
checkable rather than rhetorical.

*Theorem 4 (density).* Explicitly restricted to an exogenous endpoint. It is no
longer applied to a threshold that is the mean of the rows being counted; where
that happens, the table that uses it says the density form is a heuristic.

*Theorem 5(c).* Withdrawn as a sharp bound. It is now a relaxation: over
distributions with the same first two moments, the mass a band can carry is at
most `Sigma * pbar` with
`pbar = min{1, (vbar - v1)/(theta0 - v1), (vP - vbar)/(vP - theta1)}`, the
extreme point being two atoms. That is an upper bound on a relaxation, not the
maximum candidate count of a finite database: at `theta0 = theta1` the band is
empty while `Sigma * pbar > 0`, and the upper atom `vP` is excluded by the
half-open endpoint. The atomic staircase property stands as before.

*Evidence grade.* `docs/claim-to-code.md` states, per measured block, the data, the output task,
whether the number is measured or predicted, and what it bounds. The head-to-head
table (§V-B) is demoted to a reference comparison: its denominator is a *predicted*
19.7 us, so the ~7x is not one of this paper's results. The three-win-three-loss
split over the six bare layouts stands, with two qualifiers now in the caption: it
is measured under the bare-kernel cost model, and the 394-row instance sits below
the 512-row point where the fits begin.

*Thirteen of 98, on paper.* Section V-G derives the certificate instead of citing
it. A group with `S` units over at least `B` lines puts at most `S - B + 1` on one
line, so its band `[l, h)` is unreachable iff `S - B + 1 < l`; a move is
necessarily empty iff that holds for every observed group of the code. For the
`1 -> 2` moves that make up all thirteen this reduces to `S <= B`, and the section
works one case numerically in each direction. `exp/empty_cases.py` prints
`l - 1 - S_g + B_g` per group and writes `exp/empty_cases.csv`, one line per case
with the minimum over groups, so the count re-derives from the two published
columns without our code. It needs the CMS provider-service release and the six
MUE packs; without them it stops with the download pointer, as `exp/utilization.py`
does.

*Expanded held-out transitions.* `exp/fm1_heldout_seasons.py` extends the held-out
certificate check from one season (2026 Q1 vs 2025 Q1, 16 increases) to all five
consecutive transitions of the six public Practitioner MUE releases (2025 Q1 to
2026 Q4). The 53 upward edits fall on 53 distinct codes: 3 certify empty (again
21085, G0465 and 0562T), 8 are undecided, 5 place a group mean inside the band,
37 are unobserved, and 16 are carried (3 of 16 certified). No non-empty band is
certified empty.

*Second public programme: DME.* `exp/fm1_dme_programme.py` repeats the check on
the DME Supplier Services MUE tables, a different provider type and rule file:
twelve quarterly releases (2024 Q1 to 2026 Q4) contain 32 upward edits between
positive caps on 32 codes (15 zero-to-positive introductions excluded). Linking
the CY2024 DME by Supplier and Service release gives 20,271 supplier--code rows
over 14 carried codes, with the certificate using claim count $K$ as the
line-count floor: 1 certified empty (A7021: 35 services in 35 claims,
$S-K+1=1<2$), 9 undecided, 4 inside on the mean, 0 forced overtake and 18
unobserved. No carried code with a group mean inside the band is certified
empty.

*Second programme timing.* `exp/e1_dme_boundary.py` prices the same DME
Supplier Services MUE `4 -> 6` cap move (2024 Q2 to Q3) on three scopes from
the published aggregate: A6534 (n=441, k=37), A6533 (n=2,097, k=69) and A6530
(n=10,262, k=1,009), with published supply/claim totals expanded evenly to
claim lines (aggregate-derived, not claim micro-data). Three processes of 60
paired repetitions give `T_B/T_R = 1.18, 1.11, 1.04`: scope recompute wins all
three. Fitting both arms gives `kappa=0.110`, `Delta p=221`, `n0=2,006` rows
(against 0.214 / 127 / 594 on the Practitioner load); the criterion predicts R
at all three points with margins 210 / 59 / 98 candidate-equivalents. The
stored run is `exp/out/e1_dme_boundary.json`; rerunning needs the DME releases
under `CERTIS_DME` (default `E:/certis_data/dme`).

The empty-band statement is scoped accordingly: inside the single-threshold
theorem an empty candidate band implies an empty flip set, while validity
intervals, override interaction and the other corrections are outside that scope
and are not decided by a threshold band. The v18 sentence that read "if `B` is
empty then Omega is empty" without the qualifier is gone.

*A running example.* Section II carries four records through the paper: a
candidate that flips, a candidate masked by another rule (so not a flip), a
support change from 2 to 1 with no verdict change, and a 10-to-20-to-10 batch
whose net is zero. The same records price the two access models: 28.02 against
26.10 us before the probe, 28.02 against 29.10 after it.

*Wording.* Absolute claims were replaced by scoped ones. "Not worth retrieving" is
now "not worth retrieving under this complete cost profile"; clock-free
portability is now "a unified scaling leaves the criterion unchanged, a deployment
needs recalibration"; "existence is not cheaper than output" is now a statement
about the corresponding access model's worst case.

## Which tree this is

This is the `v1.0-pvldb20-r83` tree, the artifact for the PVLDB Vol.20 Experiment,
Analysis & Benchmark submission. The default branch of the repository holds the
earlier tree (no `data/synth`, no `exp/zero_output.py`,
`exp/lopo.py`, `exp/grid_regret.py`, `exp/units_bound.py`, `exp/fig_ratio.py`
save path); pin the tag when you clone:

```
git clone --branch v1.0-pvldb20-r83 https://github.com/YinuoWang-ncut/certis-band-retrieval
```

If the tag is missing, the released zip attached to the submission is the artifact
of record; it carries the same content.

## v20 (PVLDB Vol.20, EA&B) — what r3 added, and what it did not re-run

Five analyses were added; no timing was re-run, so each one reads records the
archive already carried. All five are reachable from `reproduce.py` and
asserted in `expected.json`.

| claim in the paper | producer | reads | output |
|---|---|---|---|
| one unit for the candidate count; certificates unchanged (10/416/0) | `exp/units_bound.py` | `exp/realband.json` | `exp/out/units_bound.json` |
| the two grids scored apart, with regret per cell | `exp/grid_regret.py` | `exp/bigscope.json`, `exp/out/same_store.json` | `exp/out/grid_regret.json` |
| leave-one-process-out over 23 processes | `exp/lopo.py` | `exp/out/veto_duel_rot_*.json`, `exp/out/calib_series_*.json` | `exp/out/lopo.json` |
| empty band against a nonempty fully masked band | `exp/zero_output.py` | `data/synth/synth_claims.csv` | `exp/out/zero_output.json` |
| build, space and the amortisation count | `exp/build_amort.py` | `exp/bigscope.json` | `exp/out/build_amort.json` |
| one correction sequence over one store, four arms, three edit tiers | `exp/closed_loop.py` | self-contained store (1,394,553 rows) | `exp/out/closed_loop.json`, `exp/out/closed_loop_percode.json` |
| the frozen tuple on an unseen CMS quarter and season | `exp/heldout_cms.py` | `data/manifest.json` (`q2026q3_ccipra_f1..f4`, `mue_2026q1_pra`) | `exp/out/heldout_cms.json`, `exp/out/heldout_rot_0..2.json` |

*The probe, and the two tuples.* Eq. (8) charges neither path: the criterion is
stated three times — verification (probe-free), a fixed band that pays the probe,
and a router that pays it before choosing, where it cancels from the decision. Two
calibrations are printed in Table 5 and never mixed: recorded scan-first
(`F_R` 14.8 us, `F_B` 19.9 us, `c_R` 11.3 ns, `c_B` 25.6 ns) giving kappa 0.441,
Delta-p 199 rows, and floors 451 (verification) and 717 (with probe); and
order-controlled over 23 runs (12.2 / 16.5 us, 7.3 / 34.1 ns) giving kappa 0.214,
Delta-p 127, floors 594 and 1,005. Each floor is `Delta-p/kappa` or
`(Delta-p + Q/c_B)/kappa` inside one record; the 959 quoted in the text is the
median of the per-record floors and is descriptive. `exp/out/tuples.json` stores
both tuples with their derivation and with the fit medians they come from.

*Table numbering in this version.* I the system ledger; II end-to-end latency;
III the two correction families; IV the two calibration tuples; V the seven fittings; VI the build. The cross-denominator
external comparison and the 24-cell case list are gone — their numbers sit in the
text of §V-B and §V-E, and the grid's confusion counts and regret are printed by
`exp/grid_regret.py`. Figure 1 is the band against the ripple set, Figure 2 the
ratio against scope.

### r4 — what the second review changed, and the numbers it added

No new measurement was run for r4; four numbers that the archive already held are
now quoted in the text, and one table was added.

* **Scope of the 600-correction replay.** min 272, p25 300, median 401, p75 3,566,
  max 5,731 rows; 427 corrections sit at or below the floor `n0 = 959` and 173
  above it, where the per-correction veto does not apply (`exp/lopo.py`, `exp/out/lopo.json`).
* **LOPO, macro and pooled.** 81.0% at the median process, **82.3% pooled** over the
  13,800 out-of-sample decisions (1 - 2,438/13,800), range 77.8-88.7. `exp/lopo.py`
  now prints both and stores `lopo_agree_pooled` / `lopo_agree_macro` / `n_decisions`.
* **Build, space and break-even (Table 7).** n = 197 -> 20.6 us; 6,969 -> 281 us;
  44,606 -> 1.9 ms; 412,875 -> 27.5 ms; space 24 B/row throughout
  (`exp/build_amort.py`, `exp/out/build_amort.json`). The saving the count divides
  comes from the *same* run Fig. 2 plots, under one reduction: 3.4 us at 6,969 rows
  and 12.0 us at 44,606 (both 8% of the scope recompute), repaid after 83 and 162
  corrections; at 412,875 the difference is not distinguishable from zero and at 197
  the scope sits below the floor, so neither has a count that repays. The earlier
  77.0 us / 25.3-correction figure came from the bare kernel with the mask and the
  override disabled and is withdrawn (`exp/fig_ratio.py`, `exp/out/fig_ratio.json`).
* **Zero output is two mechanisms, not one.** An empty band costs 6.0 us against a
  16.1 us scan; a nonempty but fully masked correction costs 80.6 us at k = 3,233
  and 85.8 us at k = 8,905 against 66.5 and 170.8 us. The generated replay therefore
  prices one regime; §6.5 measures the other (`exp/zero_output.py`).
* **Figure 2's axis.** The published per-code populations are beneficiary-days used
  as numerical sizes for generated claim-line scopes; the line counts are not observed.

### Table and figure numbering in this version (r4)

Table I the system ledger; II end-to-end latency; III the two correction families
as published; IV the seven fittings; V build, space and the amortisation count.
Figure 1 the band against the ripple set; Figure 2 the ratio against scope. Older
sections of this README cite table *roles* (§V-A end-to-end, §V-B the reference
head-to-head, §V-C the six bare layouts) rather than numbers, because those roles
survived two renumberings; the sections are stable, the numbers were not.

*`--no-data` and `--synthetic`.* `--no-data` reproduces the corpus-independent
experiments: the eleven theorem witnesses, the five stages on `data/synth`, the
six bare layouts re-fitted from stored repetitions, the boundary arithmetic, the
decision line and the three analyses over stored records. Corpus-derived counts —
the 426 in-regime moves, the 10/416/0 certificates, the 27 CMS files — need the
fetched public files; `--synthetic` reproduces the generated-workload experiments
alone. Neither flag reproduces a corpus count from synthetic input, and the paper
does not claim it.
### r7 — one record through formula, algorithm, thresholds and figure

The fourth review asked for one thing: the same calibration record has to govern
the inequality, the algorithm, the table, the figure and the artifact.

* **No threshold outside a tuple.** 959 is gone from the paper. It was the
  per-record median produced by the 14-run normalisation inside `exp/alt600.py`,
  and it was being read as if it belonged to the 23-run tuple printed in Table 5.
  The abstract now quotes the tuple's own floors, 594 (verification only) and
  1,005 (probe charged); Table 5's caption says the printed floors are the
  tuple's and that per-record fits give 494--816 verification-only.
* **The census is recounted at the tuple.** `exp/out/tuples.json` gains
  `census_600`: of the 600 corrections, 430 sit at or below 1,005 and 401 at or
  below 594; 170 and 199 are above. The 427/173 pair computed at 959 is retired.
* **Table 7 is verification-only, and its CERTIS row was recomputed.** The
  caption said the probe was included while every row was `n0 = dp/kappa`; the
  CERTIS row now reads kappa 0.214, n0 594, dp 127, and k* = -43 =
  kappa(394-594). The probe-inclusive floor stays in Table 5 and is not used here.
* **The selector uses Eq. (9).** `s4_certis.tex` chose the band "when the band is
  cheaper by Eq. (10)"; both occurrences now cite Eq. (9), the post-probe
  comparison, since the probe is paid either way. Eq. (10) remains the pre-probe
  veto.
* **Theorem 4.7.** Part (c), its proof and the paragraph after it use `M = |A_r|`
  (`pM` rows, `k = M`, `M beta + dp < kappa n`); `m = |N_r|` is reserved for the
  normalization scope. Part (b) no longer says a jump is "the run's mass": one
  atom crossed changes k by its mass, several at once by their total, and a width
  below the minimum gap is a sufficient condition for a single-atom maximum.
* **Fig. 2 reads as four points.** The caption states the marks are the
  order-controlled record's (n0 = 594, n* = 4,097), and the text says the point
  estimates favour the band at the two intermediate scopes and recomputation at
  the smallest and largest, without claiming a monotone frontier.
* **Def. 4.2** limits `rip subset band` to parameter moves and hands the
  suppression neighbours to the general contract.
* **The code now runs what the text says.** `certis.py` selected with
  `k + DP < KAPPA*n` while `DP = 316` includes the probe, i.e. Eq. (10) applied
  *after* probing. It now uses `k + P_POST < KAPPA*n` with `P_POST = DP` (127
  rows, verification only), the same rule as `exp/lopo.py:63`. On the 600
  archived corrections the two rules disagree on 28 (band chosen 172 vs 144);
  the ablation no longer quotes this count: the two 28s in circulation (this one
  and the order-flip count of the strategy replay) are different quantities, and
  the paper keeps only the archived timing and says it is archived.
* **Both records are switchable, nothing is typed twice.**
  `CERTIS_RECORD=recorded|order-controlled` (default `order-controlled`)
  rebuilds kappa, Delta-p, the probe rows, both floors (594 / 1,005 against
  451 / 717) and the veto from `CALIB`. `expected.json`'s small synthetic run
  was re-recorded under the corrected selector (routed band/recompute 2 / 80,
  above-floor 2 / 9), and `reproduce.py --no-data` passes on the packaged
  tree.
* **Page limit** holds: body and acknowledgements end on p12, references alone on
  p13; the abstract is 167 words.

### r6 — what the third review changed (cost tuples, one accounting for the build)

* **Two tuples, printed in full (Table 5).** `exp/out/tuples.json` is new and is the
  only place the constants are turned into thresholds. Row 1 is the recorded
  scan-first instrument (14.8 / 19.9 us, 11.3 / 25.6 ns): kappa 0.441, Delta-p 199
  rows, floors 451 and 717. Row 2 is the order-controlled fit over 23 runs
  (`exp/out/alt600.json`, `fits.alt` medians: 12.17 / 16.52 us, 7.31 / 34.11 ns):
  kappa 0.214, Delta-p 127, floors 594 and 1,005. No threshold in the paper mixes the
  two, and the earlier "three floors from one tuple" sentence is gone.
* **Eq. (9) against Eq. (10).** The text now says which question each answers: (9) is
  the choice a router makes *after* probing (Q cancels because both branches pay it),
  (10) compares a probed band against an unprobed recompute and therefore supports
  only a *pre-probe* veto, not a post-probe selection rule.
* **Fig. 2 and the break-even table are one run.** `exp/fig_ratio.py` now emits
  `tR_us`, `tB_us`, `saving_us` per scope and reduces with a single
  `median(tB)/median(tR)`; the ratios are 1.02, 0.91, 0.92, 1.04 and the marks moved
  to the order-controlled tuple (n0 = 594, n* = 4,097). Table VI is built from those
  records, so the numbers in §V and Fig. 2 can no longer point opposite ways.
* **427 is a retrospective classification.** Table II does not run with the
  per-correction veto enabled; the text says so at the point of use, and keeps the
  measured scope census (272 ... 5,731 rows) as the evidence it actually is.
* **Theory and notation.** Thm. 4.7 uses `M = |A_r|`, the set the band counts, with
  the normalization scope named separately; the single-rule contract of Thm. 4.6 is
  stated with its condition (each candidate unsuppressed and at `sigma = s_r*`,
  edited records evaluated separately); `|S_r|` replaces the undefined `V_r`; the
  pending interval is written as the half-open `[theta-, theta+)` of Def. 4.3 in O(1).
* **Page limit.** Body and acknowledgements end on page 12; page 13 carries the
  references only, as PVLDB requires.

### r21-r25 — where three numbers now live, and one rounding

The second and third reviews asked three questions that the paper answers by
pointing at files. Three bullets so that a reader who opens the tree finds the
same objects the paper names, in that order.

* **The IVM arm, and why the paper prints 14.4x.** `exp/ivm_h2h/` holds the
  differential-dataflow arm: `src/main.rs` (0.21.2 on timely 0.28, one worker),
  `mkdata.py` to regenerate the instance, `ivm_h2h.json` and `raw_run1..3.json`
  for the recorded runs. It separates what a re-materialisation merges:
  rebuild 1,486 ms, deliver the delta 137.2 us, certify the delta empty 153.4 us,
  per-statement floor 9.3 us. `exp/path_r_h2h/path_r_h2h.json` is the Path R
  measurement on that same instance: 9.5 us warm p50 against 13.7 us for the band,
  which is the denominator of the 14.4x the paper prints, and `aggregate.py` now
  reads that file to build the ratios rather than carrying the number: in
  `ivm_h2h.json`, `ratios.deliver_over_pathR` is 14.44, `certify_over_pathR` 16.15
  and `rebuild_over_pathR` 156,413. The older corpus-store figures survive beside
  them as `deliver_over_v8_retired = 7.15` and friends, with a
  `path_r_denominator` block naming the file the new ones divide by. The paper
  names the 9.5 us value and this directory at the point of use.
* **21 and 23 are two replays, not a typo.** The four-scope comparison behind
  Fig. 1 uses three processes at 21 repetitions each: `exp/out/mp_run1.json`,
  `mp_run2.json`, `mp_run3.json`, each with `"reps": 21`. Table 5's calibration
  record is a separate replay of 23 processes, the fits in `exp/out/alt600.json`.
  Table 2 is neither: it is one archived end-to-end measurement of 600
  corrections in 60 batches, and its routed row is pre-fix and not re-timed. The
  paper states the 21/23 distinction where the first of the two counts appears.
* **n0 is 594, not 593.** The order-controlled tuple gives dp/kappa = 127/0.214 =
  593.5; the paper prints 594 and the earlier bullet in this file said 593, which
  was the truncated value. 594 is what Table 5 prints, so this file now says 594.
  Nothing else moves: the floor's interval over the 23 fits is still 494--816
  (median 570) verification-only and 786--1,349 (median 982) probe-charged.

### r26 - the paper gained a table, so these numbers moved

* **Tables renumbered.** The revision adds a task-matched arms table at 6.2 (four arms, one
  task: path R 9.5 us, band 13.7 us, IVM deliver 137.2 us, IVM certify 153.4 us). It is now
  Table 3, so the calibration record is Table 5, Table 6 is the transfer matrix, the seven fittings are Table 7, and the controlled replay is Table 8. Every reference to a paper table in this file has been renumbered to match the
  manuscript of 2026-12-14; `tab:tuples`, `tab:fittings` and `tab:build` are unchanged as labels.
* **What the new table is for.** It is the same record this file describes under
  `exp/ivm_h2h` and `exp/path_r_h2h`, priced against one task rather than two denominators:
  asked which verdicts change the band is 10.0x the cheaper arm, asked only whether any does
  11.2x.

### r30 - the criterion as a calculator, and where it predicts an unseen deployment

* **Out-of-instance transfer** (`exp/n0_holdout/analyze.py`, Table F).
  `n0_holdout.json` was always a four-instance record: F fit, H1 replicate,
  H2 L2 group, H3 large group. The tuple fitted on F's in-range grid and
  applied whole to the other three picks the right arm on 89.2% of 2,940
  (n, k) cells across the six bare layouts (77.8% java c2 - 98.8% java int;
  per instance 89.6 / 87.3 / 90.2), wrongly admitting the band 195 times and
  refusing it 122. It is now printed and pinned in `expected.json`
  (`transfer` in `n0_holdout_summary.json`). Split by F's fitted grid, the
  1,320 cells inside score 91.0% and the 1,620 outside 87.8% (`in_grid`,
  `out_grid`). No new timing was taken.
* **`exp/scope_calculator.py`** (entry, called by `reproduce.py`). The
  decision rule as a CLI: n and k in, the selected arm, the slack and the two
  floors out; `--record order-controlled|recorded` or `--kappa/--dp/--cb-ns`
  for a deployment's own tuple. Its worked cell (3000, 200) is pinned in
  `expected.json` as `exp/out/scope_calc.json`.
* **README title and ledger count.** The heading still carried the pre-r4
  title ("Scope, Density, and a Measured Floor for..."); it now reads
  "A Scope-Aware Benchmark for Retroactive Rule Evaluation
  [Experiment, Analysis & Benchmark]". `audit.py` now counts 71 scripts.

### r32 - the line read as an optimum, and what a wrong cell pays

* **Proposition 6.1** (Sect. 6.4, `\label{prop:line}`). Under the two-term model the
  rule `k + dp < kappa n` attains `min{T_R, T_B}` at every (n, k), and a rule that
  disagrees with it on a cell pays exactly `c_B |k + dp - kappa n|` there; the proof
  is the substitution `T_B - T_R = c_B (k + dp - kappa n)` of eq. (9). The note after
  it: with only intervals for `kappa` and `dp` known, the midpoint line is the
  minimax rule, worst-case excess `c_B[(kappa_hi - kappa_lo) n + dp_hi - dp_lo]/2`.
  No measurement, no new code.
* **The price of the wrong cells** (`exp/n0_holdout/analyze.py`, Table G). On the
  2,940 held-out cells the 317 the tuple misroutes pay 22.8 ms of 617.0 ms of scope
  recompute, 3.70%. Pinned as `heldout_regret` in `n0_holdout_summary.json`.
* **Symmetric four-fold** (same table). Each instance in turn supplies the fit and
  the other three are scored whole: F 89.2%, H1 88.9%, H2 95.0% (3,240 cells),
  H3 90.0% -- worst 88.9%, regret 3.70 / 3.52 / 3.94 / 1.17%. Pinned as `four_fold`.
* **A single selectivity cutoff** (same table). `k/n < s`, with `s = 0.25` chosen
  best on F's own 480-cell fit grid, scores 88.0% on the same 2,940 cells and pays
  5.21% (32.1 ms): the criterion's two fitted numbers are what carries the transfer.
  Pinned as `selectivity`. The grid itself is materialised in r78: `exp/table480_cutoff.py`
  -> `exp/out/grid480.json` (8 n-levels x 10 k-levels x 6 bare layouts = 480 cells;
  band won 374; sweeping the observed ratios with the tied ratio on the band side,
  s = 0.25 is the smallest ratio attaining the maximum fit accuracy 91.25% = 438/480;
  the strict rule k/n < 0.25 scores 89.17% on the same grid; 36 cells sit at k/n = 0.25,
  23 of them measured band). Artifact Table A16 (Sect. A.17) prints it per layout.
* **Table 8 (controlled replay) is now two sentences** in Sect. 6.5: the four (T_R, T_B)
  pairs are printed in the text and the table is gone, so the table list is
  six entries (`tools/preflight.py` patched).

### r33 - the third host, and three wordings

* **The third host** (`exp/third_host.py`, `exp/out/vm_rot_0..6.json`,
  `exp/out/third_host.json`). Seven processes of `exp/veto_duel_rot.py --batches
  60 --rep K` were run on a two-vCPU Linux cloud guest (AMD EPYC 9Y24, 4 GB,
  Python 3.12.11, numpy 1.26.4). Refitted per process with the reference fits'
  own `exp/alt600.two_lines`: kappa 0.226 (0.215-0.236), dp 120.9, floor 519
  (484-589) verification only and 1,031 (974-1,050) with the 3.0 us probe. Both
  floors lie inside the reference host's own 23 alternating fits (494-816;
  786-1,349); kappa rises from 0.214 to 0.226. Printed as one sentence in the
  Internal paragraph of Sect. 7; the paper claims only that the stream is
  replayed and refitted, nothing about bit-identical records.
* **What is and is not identical.** The 600 scopes (n) are identical to the
  recorded run in 600/600 corrections in all seven processes; the candidate
  count (k) is identical in 331/600 (median 98 here against 97), so the two
  floors classify the same number of corrections above and below them (170
  above 1,005, 401 below 594 / 430 below 1,005). `exp/third_host.py` checks
  this and stores it under `stream` in `exp/out/third_host.json`.
* **Three wordings** (Sect. 6.4, no new numbers): the four per-instance fits
  are printed as the scores they are (89.2, 88.9, 95.0, 90.0%, worst 88.9);
  the selectivity sentence says the cutoff is chosen on the fitting instance's
  grid and what it pays (5.2%); the IVM paragraph opens by naming the two arms
  it conflates (DuckDB re-computes the aggregate; an engine that maintains the
  view is the separate arm). The midpoint rule now says the intervals are
  `taken as a box`.

### r34 - what each count can decide, and the box against the ellipse

* **Prop. 6.1 has three clauses.** With kappa < 1: (i) n alone can only veto --
  the refusal n < dp/kappa is free, and an admission at k = n pays
  c_B [(1-kappa) n + dp]; (ii) with n and an upper bound K >= k, the admission
  K + dp < kappa n is free of regret, and it is the only one that is;
  (iii) with (n, k), the rule of eq. (9) is optimal and a wrong call on a cell
  pays c_B |k + dp - kappa n|. The proof reads the gap at k = n as
  (1-kappa) n + dp > 0 and notes that it increases in k.
* **The midpoint rule no longer says the intervals are "taken as a box".**
  For a convex region E of (kappa, dp) symmetric about its centre, the centre
  line is minimax with worst-case excess c_B h_E(g), the support function at
  g = (-n, 1): the box of marginal ranges and the ellipse are its two cases.
  One fit reads both numbers, and they move together: rho(kappa, dp) = 0.59
  over the 23 order-controlled runs and 0.99 over the seven fresh processes of
  Sect. 6. The ellipse is 0.64 of the box at n = 1,200, and past n = 8,883
  (1,841 for the seven) the box's guarantee fails.
* **`exp/ellipse.py`** (provenance) prints all of those from two stored refits,
  `exp/out/alt600.json` (`fits.alt`) and `exp/kappa_runs.json`, and writes
  `exp/out/ellipse.json`. No timing, no new measurement: the script is
  arithmetic on pairs the paper already prints.

### r35 - the decision map, drawn where no fit has seen

* **Fig. 1 is new, and it is now the first thing on page 2.** Six panels, one per
  bare layout of Table 7, 3 x 2 across one column: x is log10 n, y is k, and a
  dot is coloured by the arm the stopwatch measured faster (blue band, orange
  scope recompute) on the 2,940 held-out (n, k) cells of Sect. 6.4 -- 490 per
  layout, the three unseen instances of `exp/n0_holdout/n0_holdout.json`
  offset by 0.05 decades so their grids do not overprint. The dashed line is
  dp + k = kappa n with the tuple fitted on instance 0; the grey band is
  n < n0 where dp is positive (numpy and sqlite only). Counts: 2,623 right
  (89.2%), 317 wrong, regret 22.8 of 617.0 ms (3.7%); per layout 77.8-98.8%.
  The old figures move up: the ratio figure is Fig. 2 and the grid figure Fig. 3.
* **`exp/fig_decision.py`** (provenance) reads only `exp/n0_holdout/n0_holdout.json`,
  draws the panels, writes `exp/out/decision_map.json` and
  `exp/out/figs/fig_decision.{pdf,png}` (copied to the manuscript when
  CERTIS_PAPER is set). No timing is done here; nothing in it is invoked by
  `reproduce.py`.
* **Text hardening.** The body no longer names intermediate files (a dozen
  `.py` / `.json` paths came out of Sects. 2-6; `reproduce.py` and
  `exp/scope_calculator.py` stay). Several paragraphs were tightened by a few
  words so the new figure does not push the acknowledgements off p12: the
  paper is still 12 pages of body and p13 is references only.

### r36 - the three-step recipe, and six sentence-level fixes

* **The recipe the paper now points to (Section 9: "the README gives the
  three-step recipe").** Three steps from your own machine to an arm:

  1. **Fit the tuple where you run.** Time both paths at two or more scope
     sizes and fit T_R = F_R + (a_sigma + a_d) n and T_B = F_B + (a_p + a_d) k
     from one record and one accounting. Then kappa = c_R / c_B with
     c_R = a_sigma + a_d and c_B = a_p + a_d, and dp = (F_B - F_R) / c_B; the
     floors follow: n0 = dp / kappa (verification only) and
     n0+Q = (dp + Q / c_B) / kappa once a probe of Q is charged. Do not borrow a
     tuple from another machine or another record: the six bare layouts of
     Table 7 move kappa over 57x (0.030 to 1.723).
  2. **If you have a region instead of a point, take the centre line.** For a
     convex region E of (kappa, dp) symmetric about its centre, the centre line
     is minimax, with worst-case excess c_B h_E(g), the support function at
     g = (-n, 1); the box of marginal ranges and the 95% ellipse are its two
     cases. The box is the wrong shape: one fit reads both numbers and they move
     together (rho = 0.59 over the 23 order-controlled runs, 0.99 over the seven
     fresh processes), the ellipse is 0.64 of the box at n = 1,200, and past
     n = 8,883 the box's guarantee fails. Prop. 6.1: with n alone the only free
     call is the veto n < dp / kappa; with n and an upper bound K >= k, admit
     iff K + dp < kappa n; with (n, k), take the band iff k + dp < kappa n.
  3. **Ask the calculator.** `python exp/scope_calculator.py --n N --k K
     --kappa KAPPA --dp DP` returns the arm, the slack and the floors (drop
     --kappa / --dp to use the paper's order-controlled tuple). Both n and k are
     counts a catalog already holds; nothing is timed.

  Every number in step 2 is the paper's (Sect. 6.4); nothing in the recipe is a
  constant of this machine.
* **Six sentence-level fixes from the round-10 review (m1-m6).** "three limits"
  no longer appears twice in Sect. 7; the repeated "kappa a ratio of two
  times..." clause is gone from Sect. 1.3 (the definition now stands once, in
  1.2); the abstract drops four of its numbers (median 570, 786-1,349, 27,
  2,940) and is 216 words; the Fig. 1 caption reads "Pooled right on 89.2%";
  Sect. 7 says "Sect. 6.4 adds transfer to unseen instances on that instrument"
  (the "it" with no antecedent is gone); the Table 4 caption defines new / gone
  ("codes entering and leaving the MUE file in that release") and opens with
  "Family A (MUE) as published; PTP deltas are in the text."
* **Page budget after the fixes.** Still 13 pages. The body (conclusion and
  acknowledgements) ends on p12; the reference list now begins in the last
  lines of p12 and runs onto p13, which carries nothing but references.

### r39 - the end-to-end break-even (Table 7), cross-batch state, and the acceptance map

* **`exp/e2e_breakeven.py`** (entry, record). One harness, one clock, the whole
  obligation: probe, verify, mask, emit, support write-back. 28 cells = the four
  published scopes (401 / 6,969 / 44,606 / 412,875 rows) x empty / masked /
  flip / mixed x two band densities (0.042, 0.401), one store of 3,253,957 rows
  built in-process (seed 31337), resident sorted index. Four arms: R (scope
  recompute, unprobed), fixed B (probe inside its clock), probe-first and
  veto-first routing. Before timing, every cell asserts that all four arms emit
  the same net delta (retractions included) and leave the same support array as
  full recomputation. `python exp/e2e_breakeven.py all --processes 3 --reps 60
  --stage-reps 40` on the second host (two vCPUs, AMD EPYC 9Y24, 4 GB,
  Python 3.12.11, numpy 1.26.4 -- the same cloud guest as the r33 third
  host: /proc/meminfo MemTotal 4.0 GB, about 3.3 GB available, which is
  where r39's "3 GB" came from) produced the shipped `exp/out/e2e_breakeven.json` (aggregate)
  and `exp/out/e2e_breakeven_p{1,2,3}.json` (one per process; order seeds 1-3,
  arm order reshuffled inside every repetition, state restored from a snapshot
  outside the clock, reference probe 1,855-2,050 us, drift 0.95-1.09, zero
  contaminated cells). `exp/out/_vm_full_log.txt` is that run's console log; the
  per-process file names in its header are the temporary outputs that were then
  aggregated into the three `_p*.json` records.
* **What Table 7 says.** Empty band 2.7-2.9 us at every scope (R: 4.2, 5.6,
  10.3, 63.4). At 401 rows B loses every non-empty cell (T_B/T_R 1.12-1.23).
  At 6,969 rows 0.93-0.95 sparse against 1.17-1.27 dense; at 44,606 0.70-0.89
  against 1.05-1.26; at 412,875 B wins all six non-empty cells, 0.51-0.60
  sparse and 0.80-0.92 dense. Re-keying one value edit: 4.0 us on path R
  against 18.1 ms on the flat sorted array; one code's index 9.7 ms for
  412,875 rows; the store index 1.42 s and 104.1 MB (32 B per row). The
  order-controlled tuple (kappa 0.214, dp 127) refuses the three dense 412,875
  cells and the offline oracle bounds the router's regret at 9-26%.
* **`tests/test_cross_batch.py`** (assert, 5 witnesses). X1a support 2->1
  leaves the verdict and the second batch flips; X1b without the write-back the
  flips are missed; X2 10->20->10 inside one batch nets to nothing while the
  two steps do not; X3 unit == new cap does not flip, new+1 and the old cap do,
  old+1 does not; X4 a claim dated before the new version's effective date is
  not re-judged. Pinned in `expected.json` as `exp/out/cross_batch.json`
  (passed 5, total 5) and re-run by `reproduce.py --no-data`.
* **`docs/acceptance-map.md`** (`tools/acceptance_map.py`, regenerate after any
  re-run): table-by-table and figure-by-figure, the inputs with SHA-256, the
  command, the output, and whether the check asserts or records.
* **Paper changes.** Sect. VI-F (Table 7) is new; the band-over-scope figure
  (fig_ratio) is removed from the body, so the density grid is Fig. 2. The
  routed row of Table 2 stays the archived selector. Body ends on p12; p13 is
  references only.

### r40 - hosts and wording only (round 13: no new experiment)

* **One cloud guest, not two.** The Table 7 host and the r33 third host are the
  same machine: a two-vCPU Linux guest, AMD EPYC 9Y24, MemTotal 4.0 GB
  (`free` reports about 3.3 GB available; r39's "3 GB" was that free figure),
  Python 3.12.11, numpy 1.26.4. README, CHANGELOG and the paper now name it
  identically. No file under `exp/out/` changed: every number is the r39 run.
* **Paper wording fixes only** (thirteenth review asked for no new experiment):
  Sect. 7 Internal paragraph rewritten as a host ledger (reference machine for
  Tables 1-6; second host for Table 7, its re-key and index figures and the
  seven-process rule replay; mobile Zen4 for one row group of Sect. 6.2);
  Sect. 2.4 names the second host; the abstract now carries the break-even
  outcome (0.51-0.92 at 412,875 rows; loses every non-empty cell at 401 rows;
  empty band 2.7-2.9 us everywhere); Sect. 6.6 "nowhere at 401 rows" becomes
  "loses every non-empty band at 401 rows (it wins there only when the band is
  empty)"; paired intervals "+/-5%" with the widest cell (med/mixed/sparse,
  -5.0% to +2.9%); the write-back share is scoped to the masked cells (19% at
  the lowest across all non-empty cells); the Table 7 note gives the host and
  the ratio definition (paired median over 180 (rep, process) pairs); kappa is
  printed as 0.2143 where kappa n = 88,480 is derived; p99 is reported (33.0
  vs 18.1 us at 401 rows masked/sparse; 355.5 vs 662.4 and 2,002 vs 2,438 at
  412,875 rows; p99 reverses the p50 sign in 2 of 28 cells); the conservative
  tuple on this host is stated with its price (9-26% over the offline oracle).
* **Page budget kept**: body and acknowledgements end on p12; p13 is references
  only. The cuts that made room were wording only; every table, figure and
  headline number stays.

### r41 - four one-line wording fixes (round 14: Accept, no new experiment)

* **Sect. 7 Internal.** The second host's own processes are separated from the
  replay of Sect. 6.4: seven further processes of that replay on the second
  host give kappa 0.226 and floors 519 and 1,031 rows, inside the reference's
  23-fit spans; the 600 scopes are the same, the candidate count k differs for
  part of them because the platform's cap values differ. The drift quoted is
  the Table 7 harness (0.95-1.09, reference probe 1,855-2,050 us); the older
  "+/-13% loop" sentence is removed, since no record in this package supports
  it (clean-cell drift: mp_run 0.93-1.08, masked_pipeline 0.96-1.06, e2e 0.95-1.09).
* **Sect. 6.4.** One closing sentence: on the second host of Sect. 7, seven
  processes of the same 600 scopes likewise fit inside the reference's
  23-process spans (kappa 0.226; floors 519 and 1,031 rows).
* **Abstract.** The index is a precondition, not a charged term ("charged --
  probe, verification, write-back -- and the index is resident"), and the two
  middle scopes are named ("splits by shape in between: it wins the sparse
  cells and loses the dense ones at 6,969 and 44,606 rows"). 201 words.
* **Sect. 6.6.** The p99 sentence now adds that the other eleven non-empty
  cells at 6,969 and 44,606 rows keep the p50 sign at p99.
* No file under `exp/out/` changed; every number is the r39 run. Page budget:
  body and acknowledgements end on p12, p13 is references only.

### r42 - round-15 review: title, abstract, accounting, and text (2026-12-22)

Fifteenth review (EA&B positioning: a "protocol plus reversal" paper, not a
faster engine). No new experiment was run; no file under `exp/out/` changed.

* **Title and abstract** replaced with the review's wording; the abstract no
  longer quotes Table 2 latencies. The title is updated in this file,
  `.zenodo.json` and `CITATION.cff`.
* **Table 2 / Sect. 6.1 reconciliation.** 600 corrections = 60 batches of 10
  distinct rules at pi_c = 1% (round(0.01*10^3) = 10); the three arms time the
  same 600 events (316 cap / 251 pair / 33 relative, corrected from
  56/36/8, 63/31/7, 61/32/7 which had no archived source); flips 42,116
  archived against 42,111 in the deterministic rerun (seed 20261128, same on
  all three paths); the 300/300 set-equality comes from a separate both-path
  duel (seed 31337, 30 batches). The "archived selector" row is the old
  routing rule, a historical control, not Eq. (9).
* **Sect. 5 / 6.4 / 6.6.** Four path names fixed (always scope recompute R,
  always band B, probe-first PF, veto-first VF); the 24 cross-store cells
  reported in full (18 agree / 4 false admit / 2 false refuse, 150.6 us);
  82.3% labelled leave-one-process-out within-trace accuracy; 1.16x / 1.05x
  labelled composed totals from archived arms; Table 7 labelled "one
  correction from probe to write-back at a resident index".
* **Sect. 4.4 and Proposition 6.1.** 0 <= k <= n stated explicitly; no
  distribution-free lower bound claimed; the proposition split into three
  regions (Delta p >= kappa n: n alone vetoes; n + Delta p < kappa n: n
  alone admits; otherwise k or an upper bound is needed), inside the fitted
  cost model only.
* **Sect. 6.2, 6.3, 6.5.** Same-engine PostgreSQL arm restricted to a
  candidate-count obligation (176 vs 178 us; forced BRIN labelled a
  diagnostic); "the engines are dominated" removed; the three evidence
  classes named separately (observed rule-release changes, replayed
  streams, aggregate certificates); 57 adjacent-release movements against
  116 baseline-relative moves; the 13/98 emptiness certificates labelled a
  certificate count, not a production zero-output rate.
* **Sect. 4.** Support-state example sigma 2 -> 1 (no output) then 1 -> 0
  (retraction due).
* **Page budget kept**: 13 pages, body and acknowledgements end on p12,
  references alone on p13.

### r43 - round-15 review: the closed loop, and the held-out CMS quarter (2026-12-22)

Fifteenth review (EA&B; two required experiments). Two producers added,
`exp/closed_loop.py` and `exp/heldout_cms.py`; both are reachable from
`reproduce.py` (closed loop: one process x one rep, no corpus; held-out: one
replay under the corpus branch) and their deterministic fields are asserted
in `expected.json`.

* **Closed loop** (`exp/closed_loop.py`; `exp/out/closed_loop.json`,
  `closed_loop_p1..3.json`, `closed_loop_percode.json`). One store of
  1,394,553 rows, 12 codes (4 scopes x 3 shapes), one correction sequence of
  144 corrections in 12 rounds, value edits at 0 / 2 / 16 per trace
  (0 / 1.4% / 11.1%), re-key = delete + insert on the flat sorted index.
  Four arms R, B, PF, VF; 3 processes x 12 reps; a full oracle recompute
  every batch (1,728 checks per process, 0 mismatches). Trace totals (ms):
  zero R 200.2 / B 222.5 (1.11x) / PF 206.8 (1.03x) / VF 198.6 (0.99x);
  low R 196.6 / B 230.8 (1.17x) / PF 218.4 (1.11x) / VF 208.3 (1.06x);
  high R 191.4 / B 384.7 (2.01x) / PF 355.8 (1.86x) / VF 352.5 (1.84x).
  p50 288-470 us, p99 6.1-17.3 ms; index 44.6 MB (32 B per row, keys
  16.7 MB), store build 0.83 s, re-key 9.5 ms against 2.4 us on R, q3/flip
  index build 16.4 ms for a 329 us saving at m* = 50; band wins 2 of 12
  codes; phi* = (200.2 - 198.6) / 9.5 = 0.17 edits per trace = 0.12%.
* **Held-out CMS quarter** (`exp/heldout_cms.py`; `exp/out/heldout_cms.json`,
  `heldout_rot_0..2.json`). The frozen order-controlled tuple (kappa 0.21433,
  dp 127.397, probe 3.0 us = 88 rows) scored on 2026 Q3 practitioner PTP
  (2,325,598 pairs, 17,672 codes, 2,633,389 raw rows) plus 2026 Q1 MUE
  (15,060), n_l 2,848,086, fresh seeds, 600 corrections x 3 replays.
  Agreement 86.8% -> 84.5% (pooled 86.0% -> 84.2%), false admit/refuse
  54/33 -> 57/36, composed fixed 11,969 -> 12,277 us, PF 1.164x -> 1.155x,
  VF 1.053x -> 1.046x, extra 3.31% -> 4.20%; refit kappa 0.198 -> 0.162,
  dp 128.4 -> 126.4; stopwatch band 9.0% -> 12.7%. Same CMS programme
  (generated claims), not a second public workload.
* **Text.** Sect. 6.4 gains the held-out paragraph, Sect. 6.6 the closed-loop
  paragraph (its table is folded into text, so there is no Table 8); Sect. 7
  and Sect. 9 updated. Title, abstract and Table 2 numbers are unchanged.
  13 pages; body and acknowledgements end on p12, references alone on p13.

### r44 - round-16 review: rule count, closed-loop tiers, protocol names (2026-12-23)

Sixteenth review (EA&B; 85.8, accept with conditions: F1-F3 fixable-major,
m1-m4 minor; no new experiment). Text-level fixes and one stored record
field; no timing re-run.

* **F1.** `10^3` (Table 2 caption, Sect. 6.1, Sect. 2.2; extracts from the
  PDF as "103 rules") is now `1,000` in all three, matching
  `w12_results.json` (`n_rules = 1000`, `pi_c = 0.01`, 10 rules per batch).
* **F2.** Sect. 6.6 drops the break-even edit rate (0.17 edits per 144
  corrections, 0.12%) and the "6% spread between processes" clause; it now
  reports the measured tiers: only VF below R at zero by 0.8% at the median
  process (0.2-2.7% across the three processes, against a 20-23% spread of
  the process totals), no routed path winning at zero edits, and every
  routed path 6-17% above R at two edits per trace (1.4%). The conclusion
  replaces "once value edits exceed 0.1% of corrections" with the same
  measured-tier sentence.
* **F3.** The held-out paragraph names the protocol: 86.8% (86.0% pooled)
  is the same frozen tuple scored on the quarter it was fitted on; the
  leave-one-process-out refits per process (81.0%, 82.3%); three replays of
  600 decisions, no refitting in the comparison. Sect. 7 and Sect. 1 carry
  the in-sample qualifier.
* **m1.** `exp/tab2_main.py` and `exp/out/tab2_main.json` gain `n_rules`
  (1000) and `edits_by_kind` (cap 316, pair 251, rel 33); `expected.json`
  asserts both.
* **m2/m3/m4.** "6% spread" removed; Sect. 6.6 labels both re-key/store
  pairs with host and row count; `exp/closed_loop.py` docstring corrected
  to 144 corrections and 1.4% / 11.1%.
* 13 pages; body and acknowledgements end on p12, references alone on p13.

### r45 - round-17 review: held-out counts, spread definition, over-admission (2026-12-23)

Seventeenth review (EA&B; 86.5, accept with conditions: F1-F3
fixable-major, m1-m3 minor; no new experiment; text only).

* **F1.** Sect. 6.4 gives the median-replay error counts with their
  denominator: 57 false admissions and 36 false refusals per 600 decisions
  (93 of 600 wrong -> 84.5%), and 46/33 on the fitted quarter (79 of 600
  wrong -> 86.8%). The earlier "54/33" were marginal medians (54 and 33
  from different replays) and did not sum to the stated rate.
* **F2.** Sect. 6.6 replaces "a 20-23% spread of the process totals" with
  R's three process totals around their median: 227.4 / 200.2 / 181.6 ms,
  a 22.8% spread. The other arms' zero-edit spreads are 21.9 / 14.6 /
  20.2%.
* **F3.** Sect. 6.4 replaces "the frozen tuple errs conservative" with the
  archived direction: the frozen tuple chooses the band 94 times per 600
  in every replay (15.7%) against 73-81 actual stopwatch wins, with 57
  false admissions to 36 false refusals; 7.29 / 36.8 ns are labelled as the
  calibration refit.
* **m1-m3.** Table 2 caption drops the unsourced "cross-process sd
  0.002-0.004"; Sect. 2.2 gives |D| from 2.9e5 (not 10^6) to 1.7e7; the
  abstract says median scope-recomputation latency.
* 13 pages; body and acknowledgements end on p12, references alone on p13.

### r56 - durability-on counterfactual; reference mix 22.9% (2026-12-28)

* New `exp/sqlite_durability.py` runs the Table 10 whole-obligation transaction under durability on (SQLite `journal_mode=DELETE`, `synchronous=FULL`, same 3,253,957-row store, 3 processes x 30 paired reps) on all 12 Table 10 cells (4 scopes x 3 shapes, flip dense). The band wins at p50 in 12/12: full B/R spans 0.72-0.97; 401/mixed rises from 0.51 to 0.96, 412,875/masked from 0.32 to 0.72; durability off moves B/R by up to 0.57 points in favor of the band. p99 reverses in two 401-row cells (1.09x); checks pass on all 12 cells; stored in `exp/out/sqlite_durability.json`.
* Table 10 gains a `full` column with all 12 durability-on p50 B/R values; Sect. 6.6 reports 12/12 p50 wins, the 0.72-0.97 range, the up-to-0.57-point shift and the two-cell p99 reversal. Abstract unchanged (frozen).

* Text compressed to keep 13 pages: body and ACK end p12, p13 REFERENCES alone. Artifact manifest/expected/claim updated; audit clean (89 scripts); reproduce.py --no-data all assertions hold.

### r55 - second generator: relative-score rule family (2026-12-28)

* Added a second generator, relative-score claims (float score, rule s > lambda, no cap; moved 0.80 -> 0.40, standing 0.60; densities 0.060/0.300), to test whether the break-even result is specific to the cap/unit generator. New `exp/second_generator.py`: same 4 scopes x 3 shapes x 2 densities plus 4 empty cells, 3 processes x 60 paired reps, state reset outside the clock, checks all pass. Table 9 bottom block: band wins 5/24 non-empty cells (44,606 sparse 0.90-0.96; 412,875 masked/mixed sparse 0.97), loses 412,875 dense (2.63-3.18x) and all 401-row cells (1.25-1.40x); fitted boundary moves with per-element costs (kappa 0.214 -> 0.031).
* New `exp/second_generator_criterion.py`: fit verification-only R(n) and candidate-gather B(k) on one instance, freeze kappa=0.031 and dp=251, score 10 n x 12 k = 340 held-out (n,k) cells over three held-out instances: Eq. (9) 328/340 = 96.5%, cutoff k/n < 0.25 265/340 = 77.9%; b=63, c=0; regret 0.71% vs 30.75%.
* Sect. 6.5/6.6: Table 9 gains the bottom block and caption now names both generators; a new "Second generator" paragraph reports 5/24 wins, the fitted boundary and the 328/340 vs 265/340 check. Text compressed to keep the 13-page red line (body and ACK end p12, p13 is REFERENCES alone). Abstract unchanged (frozen in CMT).
* Artifact: manifest, claim-to-code and expected.json updated; audit clean, reproduce.py --no-data all assertions hold.

### r54 - round-24 rewrite: readability, constant-cutoff transfer to DME, durability scope (2026-12-28)

* **Abstract frozen** (CMT upload unchanged); the abstract-level 401-row
  wording is unchanged by instruction.
* **Readability.** §6.4–6.6 rewritten claim-first with numbers moved to
  Table 10 caption and `exp/out/closed_loop.json`; short fragments replaced
  by full sentences; Table 2 caption defines PF/VF and the archived
  selector; §1.3 endings made plain.
* **Constant cutoff on DME.** §6.6 notes k/n<0.25 matches (9) in accuracy
  class on the (n,k) grid (88.0% vs 89.2%) yet puts all three DME scopes
  below threshold (0.084, 0.033, 0.098), predicts the band, and is wrong
  3/3 while (9) predicts scope with margins 210/59/98.
* **Durability scope.** Engine comparisons now read "whole obligation with
  durability off" in §1.3, §6.2, §6.6, Table 10 caption and Conclusion.
* **Minor fixes.** 42,116 archived / 42,111 deterministic rerun; misroute
  cost labelled 4.20% of summed recompute (3.31%); Table 10 caption gives
  B/R ranges and p99 reps per engine (SQLite 90, PG 30); README kappa bullet
  corrected (0.4414 recorded scan-first sensitivity; 0.214 order-controlled
  normative).
* **Artifact.** No data or script changed; audit clean (86 scripts),
  `reproduce.py --no-data` all assertions hold. 13 pages; body and
  acknowledgments end p12, p13 is REFERENCES alone.

### r53 - round-23 review: harness--engine reconciliation, second engine, notation and scope (2026-12-28)

* **M1/harness vs engine.** Sect. 1.2 and Conclusion now limit the 401-row
  loss to the Python controlled replay (1.12-1.23x) and name the SQLite /
  PostgreSQL whole-obligation win (0.51-0.80x); the abstract is frozen and
  unchanged.
* **P1-7 second engine.** Table 10 adds PostgreSQL 16.4 on the same
  3,253,957-row store and transaction (3 processes x 10 paired reps,
  synchronous_commit=off): checks 12/12, band wins 12/12, B/R 0.12-0.88 at
  p50 (401: 0.56-0.83), p99 max 0.875; stored in `exp/out/pg_obligation.json`
  and asserted structurally. New `exp/pg_obligation.py`.
* **Minor fixes.** Sect. 6.6 range 0.70-0.95; PostgreSQL restricted run
  points to Table 10's separate 3,253,957-row instance; Table 5 is cited,
  spans both columns at 8 pt; Tables 3/4/10 called out; Table 10 caption
  names host, durability and p99 definition; closed-loop code-win sentence
  gives edit rates and counts.
* **Scope.** Sect. 4.2 states all five stages are in the accounting and the
  end-to-end clocks run probe to write-back (COMMIT in Table 10), with
  build/re-key separate; notation callout in Sect. 4.2.
* **Artifact.** Manifest, claim-to-code and expected.json updated; audit
  clean (86 scripts). Abstract unchanged; 13 pages, body and
  acknowledgments end p12, p13 is references alone.

### r47 - B1 engine obligation, B2 certificate coverage (2026-12-27)

* **B1 Table 9.** SQLite 3.53.1 runs the whole obligation (audit INSERT,
  verdict UPDATE and COMMIT inside the clock) over a 3,253,957-row store,
  12 cells, 3 processes x 30 paired reps: checks pass 12/12, band faster
  12/12, B/R 0.20-0.80 at p50, p99 max 0.982; at 401 rows band wins
  (0.51-0.80) where the NumPy controlled replay loses (1.12-1.23).
* **B2 coverage.** The empty-band certificate is extended to all 29
  ever-moving codes (18 carried, 11 not: 9 absent, 2 national-only) and the
  held-out 2026 Q1 MUE season (16 increases: 2 empty, 4 undecided, 4 inside,
  6 unobserved; zero non-empty band certified empty).
* **A-section fixes.** k/n provenance (600-correction stream, n=401, k=97,
  ratio of medians 0.24), duplicate scope sentence removed, three 2024
  SIGMOD Companion references added, README and claim-to-code table numbers
  corrected, transfer wording aligned.
* **Artifact.** New exp/sqlite_obligation.py and
  exp/certificate_coverage.py; manifest and claim-to-code updated; audit
  clean (82 scripts). Abstract unchanged. 13 pages; body ends p13 and
  references complete on p13.

### r46 - round-18 cold review: controlled replay named, transfer matrix, obligations (2026-12-27)

Eighteenth review (cold read, 81.0/100, 30% acceptance; F1-F5,
m1-m7, T1/T2). Text and one derived table; no new timing.

* **T1-1/T1-2.** Sect. 6.6 names the controlled replay (one correction
  from probe to write-back, resident index, 60 reps x 3 processes, second
  host, store 3,253,957 rows; the 412,875-row cells are those quoted in the
  abstract). Sect. 6.1 labels the verification-only 1.04 as a different
  accounting and gives per-run medians 1.01/0.91/0.92/0.99 with paired
  bootstrap intervals.
* **T1-3/T1-4.** Density is defined as k/n throughout; the ratio figures
  are labelled as medians of per-run ratios vs ratios of per-process
  medians in docs/claim-to-code.md.
* **T1-5.** Sect. 1.2 and 6.4 place the criterion beside a constant
  k/n < 0.25 cutoff: 89.22% vs 87.99%, regret 3.70% vs 5.21%, b=286,
  c=250, exact McNemar p=0.1305; same accuracy class.
* **T2-1a.** Table 6 gives the 6x6 cross-implementation transfer matrix
  (diagonal mean 89.2, off-diagonal 79.3, range 54.5-95.3).
* **T2-1b/1c, T2-2b.** Obligation exits and policy outcomes on the 600
  corrections are reported together; robustness across the second host,
  width pairs, held-out quarter and leave-one-process-out is summarized.
* **m1-m7.** Runtime/JIT moves kappa (not "representation"); cell tags use
  scope rows; five 2025-2026 PVLDB references added; one denominator fixed;
  break-even stated at this scope; a_sigma/a_p/kappa defined; calibration
  and held-out quarters named.
* **Artifact.** New exp/r46_analyses.py and exp/out/r46_analyses.json;
  manifest and claim-to-code updated; audit clean (80 scripts).
* **Page.** The grid figure is removed from the body for space; body and
  acknowledgements end on p12, p13 is references only.
