# Where each claim comes from

One row per claim a reviewer could try to falsify. The `check` column is the honest
part:

* **assert** — `reproduce.py` compares the produced file against `expected.json`
  and exits non-zero on any mismatch. Host-free.
* **record** — a property of the machine. Printed beside the paper's value, never
  asserted. See the `recorded` section of `expected.json`.
* **†** — needs the corpus: the 27 CMS releases (`data/fetch.py`), or the ~10 GB
  CMS utilisation release, which is not redistributed.

`python reproduce.py --no-data` covers every row without a dagger.

Two conventions this table has to keep straight, because the paper's own
arguments turn on them:

* **instrument** — a row about a *bare kernel* (the two access paths with the
  mask, the probe and the overlay removed) and a row about the *pipeline* (all
  five stages) are different measurements of the same $(n,k)$.  They are marked
  as such; quoting one against the other is the error Sect. V-A is about.
* **producer** — every row names the script that prints the number, and every
  script named here is reachable from `reproduce.py`.  That property is
  machine-checked by `tools/audit.py`, not asserted here.
* **median, not mean** — every timing the paper prints is a p50. Means are
  recorded in the files and deliberately not printed: the band's warm tail
  reaches 1.1 ms at n = 450 (`exp/path_r_h2h/path_r_h2h.json`), so its mean is a
  function of the tail draw rather than of the work, and a mean quoted beside a
  p50 would read as a second, disagreeing measurement.

Section letters are the r4 draft's.  The workload paragraph is §II-B, the
boundary arithmetic is §V-D, the reference head-to-head numbers are §V-B and
the six bare layouts are §V-C.  Table numbers are the r4 draft's too — I the
system ledger, II end-to-end latency, III the two correction families, IV the
IV the two tuples, V the seven fittings, VI the build — so rows below that cite a table by
role rather than by number still resolve.  The script and output columns are
unchanged and are what the check reads.

| § | claim | script | output | check |
|---|---|---|---|---|
| III, Thm. 1–5 | the eleven statements, one witness each | `tests/test_theorems.py` | stdout: `11 / 11 passed` | assert (exit status) |
| S2.1, S6.3: a cap rule is `units <= C`, judged as `x >= theta` with `theta = C + 1` | `tests/test_cap_endpoint.py`, `exp/out/cap_endpoint.json` |
| IV-B | degree, end-dating, modifier distribution | `exp/degree.py` | `exp/degree.json` | assert |
| IV-B | published delta vs reconstruction; 4,249 / 4,146; zero disappeared pairs; 14 end-dated deletions; 5 of 7 indicator flips; 31 unsigned revisions | `exp/delta.py` | `exp/delta.json` | assert |
| IV-B | relative regimes (b)/(c), semi-synthetic | `exp/regime_bc.py` | `exp/regime_bc.json` | assert |
| IV-D | `kappa = 0.4414`, `n_0 = 451.3` rows from four fitted constants | `exp/boundary.py` | `exp/boundary.json` | assert |
| IV-D | the second accounting, `kappa = 0.0696` (read 0.762 before the predicate fix; the paper prints neither) | `exp/cost_model.py` | `exp/cost_model.json` | record |
| V-E | `Delta p` and the decision line solved for `a_d` | `exp/n0_impl/dline.py` | `exp/n0_impl/dline.json` | assert |
| V-E, Tab. VII | the six bare layouts: `kappa` and `k*` per layout | `exp/n0_holdout/analyze.py` | `exp/n0_holdout/n0_holdout_summary.json` | assert |
| V-E | four-fold transfer (89.2 / 88.9 / 95.0 / 90.0%), the price of the misrouted cells (3.70% = 22.8 of 617.0 ms), and a one-parameter selectivity cutoff (s = 0.25 on F's fit grid: 88.0%, 5.21%) | `exp/n0_holdout/analyze.py` | `exp/n0_holdout/n0_holdout_summary.json` (`four_fold`, `heldout_regret`, `selectivity`) | assert |
| V-D, Prop. 6.1 | the line attains min{T_R, T_B} and a wrong cell pays c_B abs(k + dp - kappa n); midpoint line minimax under intervals | proof by substitution of (9) | - | proof in the paper, no code |
| V-E, S9 | the criterion as a calculator: (n, k) in, arm and floor out; the worked cell (3000, 200) is a band win, slack 315 | `exp/scope_calculator.py` | `exp/out/scope_calc.json` | assert |
| V-E | six probe rows in the units of (6) | `exp/n0_robust/probe_rows.py` | `exp/n0_robust/probe_rows.json` | assert |
| V-E | `kappa` against \|D\|: one run per size, 0.034 / 0.0333 / 0.0270 | `exp/n0_impl/scale.py` | `exp/n0_impl/scale.json` | record |
| V-E | `kappa` over 50 fresh processes per cell: medians 0.0337, 0.0311, 0.0276; `c_R` 0.258/0.258/0.266; `c_B` 7.62/8.34/9.48 | `exp/n0_impl/scale_reps.py` | `exp/n0_impl/scale_reps.json` | record |
| V-E | the seven end-to-end re-runs, span 0.26–0.46 | `exp/fit_kappa_runs.py` | `exp/kappa_runs.json` | folded into `exp/boundary.json`, span printed not asserted |
| V-B, Tab. V | path R on the 436-row instance the engines share: 9.5 µs warm, 10.5 µs cold; the band end to end 13.7 / 15.4 µs, so 1.44x | `exp/path_r_h2h/` | `exp/path_r_h2h/path_r_h2h.json` | record |
| V-B, Tab. V | the same scope on a second microarchitecture (Zen4 mobile, 6 cores): 16.45 / 22.25 µs, 1.35x from the two medians and 1.37x as the median of three paired runs, 1.43x cold against 1.46, both paths 1.73x / 1.62x in level | `exp/cross_machine.py --quick --tag box2` x3, then `--merge box2` | `exp/cross_machine_box2.txt` | record — `--merge` recomputes the aggregate from `cross_machine_box2-r*.json` and refuses when they are absent; that box returned only its run summary, so the three per-run files are not shipped |
| V-B, Tab. V | the reference head-to-head, divided by that measured denominator | `exp/ivm.py`, `exp/ivm_h2h/`, `exp/java/CountOracle.java` | `exp/ivm.json`, `exp/ivm_h2h/ivm_h2h.json` | record |
| V-D | 116 moves, 98 empty bands, the cap-table bounds | `exp/cheap.py` | `exp/cheap.json` | assert |
| V-F | a verdict for all 116 observed moves; 13 certified empty | `exp/utilization.py` | `exp/utilization.json` | record — the 10 GB input is not shipped |
| V-F | the tightest slack per case, so the thirteen re-derive | `exp/empty_cases.py` | `exp/empty_cases.csv` | † |
| V-D | the fetch/scan ratio, 17.2, machine-independent part only | `exp/rank_probe.py` | `exp/rank_probe.json` | record |
| V-D, Tab. V | the two calibration tuples, printed in full and never mixed: recorded scan-first (14.8 / 19.9 us, 11.3 / 25.6 ns) -> `kappa = 0.441`, `Delta p = 199` rows, floors 451 and 717; order-controlled over 23 runs (12.17 / 16.52 us, 7.31 / 34.11 ns) -> `kappa = 0.214`, `Delta p = 127`, floors 594 and 1,005. The 600-correction replay under both protocols: none faster down the band in all 23, 362 slower in all 23, 28 protocol-flipped, agreement 81.0\% against 77.3\%; the 959 quoted in the text is the descriptive median of the per-record floors | `exp/alt600.py`, `exp/out/tuples.json` | `exp/out/alt600.json`, `exp/out/tuples.json` | assert |
| V-D | the two protocols read the same 600 corrections (`stream_identical`) | `exp/alt600.py` | `exp/out/alt600.json` | assert |
| V-D | the three policies over the 600 corrections, both criteria read off the *order-controlled* record (`certis.CALIB`, kappa 0.2143, dp 127.4 rows, probe 3.0 us = 88 rows): probe-first 1.16x the fixed scan taking the band on 74, the (10) veto refusing 430 of the 600 probes at 1.05x (9 of the 74 band choices lie inside the refusal, so 65 probes are bought to use it); the twelve published cells re-decided at each cell's own probe price, criterion vs stopwatch 12 / 11 / 10 of twelve in three processes | `exp/policy600.py` | `exp/out/policy600.json` | assert |
| V-E | band density ceiling from two published columns: 426 in-regime moves, the day-level ceiling saturating at the day count on 291 of them (271 with the band's lower edge at 1) | `exp/realband.py` | `exp/realband.json` | † |
| V-E | one unit for the candidate count: line-level `floor(S/l)` against the conservative denominator `N`; the day-level ceiling saturates on 291, the line-level one exceeds the day count on 266, and every certificate holds --- 10 certified, 416 silent, 0 refused | `exp/units_bound.py` | `exp/out/units_bound.json` | assert |
| V-E | the two grids scored apart with regret: beyond the tie band on the 24-cell grid 14 of 15 agree, one false refusal, no false admission, 86.5 us; on the 70-cell single-store grid 14 false admissions, 2 of them outside +-20%, 2.08 ms | `exp/grid_regret.py` | `exp/out/grid_regret.json` | assert |
| V-D | the scope of the 600 corrections: min 272, p25 300, median 401, p75 3,566, max 5,731 rows; 430 at or below the probe-inclusive floor 1,005 (of which 401 at or below the verification-only floor 594), 170 above the probe-inclusive floor where the per-correction veto does not apply | `exp/lopo.py` | `exp/out/lopo.json` | assert |
| V-D | leave-one-process-out: fit on 22 processes, score the 23rd --- 81.0% at the median process, **82.3% pooled** over 13,800 decisions (1 - 2,438/13,800), range 77.8-88.7; 1,090 false admissions and 1,348 false refusals; 17.1 ms of extra time (5.6% of the summed scope recompute) | `exp/lopo.py` | `exp/out/lopo.json` (`lopo_agree_pooled`) | assert |
| V-F | zero output is two regimes: an empty band at 6.0 us against a 16.1 us scan, a nonempty fully masked band at 80.6 us against 66.5 | `exp/zero_output.py` | `exp/out/zero_output.json` | assert |
| V-F | what the copy costs (Table 8): 24 B/row; 20.6 us at n = 197, 281 us at 6,969, 1.9 ms at 44,606, 27.5 ms at 412,875. The two arms and the saving come from the run Fig. 2 plots, one reduction: 3.4 us at 6,969 rows (repaid after 83 corrections) and 12.0 us at 44,606 (162); at 412,875 the difference is -48.5 us, at 197 it is -0.3 us and below the floor, so neither repays. The 77.0 us / 25.3-correction figure of r4 is withdrawn: it came from the bare kernel with the mask disabled | `exp/fig_ratio.py` + `exp/build_amort.py` | `exp/out/fig_ratio.json`, `exp/out/build_amort.json` | assert |
| V-E, Fig. 1 | the 80-cell per-scope grid: 8 scopes x 10 densities; agreement 47-50/80 across nine stored runs (48-50 at reps=25), all errors refusals. Not comparable across columns: each scope brought its own store | `exp/grid80.py` | `exp/out/grid80.json`, `exp/out/grid80_runs/` | record (needs the prototype) |
| V-A, Fig. 2 | the four published scopes at $k/n = 0.183$ in one store of 1.39e6 rows: the median of per-run ratios is 1.01, 0.91, 0.92, 0.99 (verification only, probe excluded). The largest is the store's: 0.98 at 0.5e6 and 1.59 at 6.4e6, the other three within 5% | `exp/masked_pipeline.py`, `exp/scope_vs_D.py` | `exp/out/masked_pipeline.json`, `exp/out/scope_vs_D.json` | record (asserted) |
| V-E, Fig. 1 | the fixed-|D| grid: 70 cells (7 scopes x 10 densities) in one store of 6,356,470 rows and one layout; band stops paying at $k/n$ = 0.02 / 0.14 / 0.09 for n = 2e4 / 1.5e5 / 4.1e5; criterion over-admits 14 cells, refuses none; T_R carries 18.5 ns per candidate against T_B's 31.7 | `exp/same_store.py` | `exp/out/same_store.json` | record (asserted) |
| V-E, Fig. 2 | the store-size confound: at n=412,875, k=75,556 the ratio moves 0.37 -> 1.02 as the store grows 0.4M -> 6.6M lines while c_R stays 5.8 ns | `exp/store_size.py` | `exp/out/store_size.json` | record (needs the prototype) |
| III | the density-form null model, its proof and the two checks | `exp/boundary.py` | `docs/density-form.md`, `exp/boundary.json` | assert |
| V-E, Tab. V | the criterion against the stopwatch, scored with the normative order-controlled tuple: 24 cells, 18 agree; the confusion matrix 5/4/2/13, 4/9 within 20% of a tie, 14/15 beyond, and no false admission beyond the tie band | `exp/bigscope.py` | `exp/bigscope.json` | record (needs the prototype) |
| V-A, instrument: pipeline | the five stages at the published sizes, under the stated build rule: 1.01-1.02 / 0.90-0.94 / 0.83-0.98 / 0.99-1.01 times the scan at $k/n=0.183$ over three processes, Delta-complete on all four; the eight builds span 0.50-1.22 at the largest scope, which is why the range and not a point is printed | `exp/masked_pipeline.py` | `exp/out/masked_pipeline.json`, `exp/out/mp_run{1,2,3}.json` | record |
| V-A, instrument: bare kernel | the same cell priced on its own: path R 106 us with a boolean-index compaction against 59-64 with `compress`, path B 64 either way, so the compaction choice alone moves the cell from 0.63x to 1.0-1.08x; the `take` gather is 1.2-1.9x faster on a contiguous band but does not reproduce across processes (34.3 / 34.6 / 56.8 us), which is why it is not built with | `exp/build_triple.py` | `exp/out/build_triple.json` | record |
| V-B | the second microarchitecture: box 1 at 9.5/13.7 $\mu$s and box 2 at 16.45/22.25, ratios 1.44 and 1.35; box 2 run 1 is 1.3921$\times$ run 3 in level but only 1.0244$\times$ in ratio | `exp/cross_machine.py --quick --tag box2` | `exp/cross_machine/{box1,box2-r1,box2-r2,box2-r3,summary}.json` | record |
| V-E | verification versus scan on the same 600 corrections: 0.90 at the median, 1.04 in aggregate, 410 of 600; probe 6.4 against a 14.6 us scan | `exp/fullpath_band_vs_scan.py` | `exp/fullpath.json` | record (needs the prototype) |
| V-A | end-to-end ordering and `Delta`-completeness on five policies | `exp/e2e_repro.py` | `exp/e2e_repro.json` | record (needs the prototype) |
| V-A | the two primitives and their crossover: compaction by `compress` wins from 2.8e4 elements and a boolean index below 1.8e4; gathering scattered identifiers costs 221 us by fancy indexing against 321 through `take` | `exp/prim_cost.py` | `exp/out/prim_cost.json` | record |
| V-A, Fig. 2, Tab. V | the ratio against scope at $k/n=0.183$, three processes of 21 repetitions, paired bootstrap intervals, floor and break-even placed from the order-controlled tuple (n0 = 593, n* = 4,097) before anything is timed; ratios of per-process medians 1.02, 0.91, 0.92, 1.04 with `tR_us` / `tB_us` / `saving_us` per scope and one reduction, `median(tB)/median(tR)` — the same records Table VI prints | `exp/fig_ratio.py` | `exp/out/fig_ratio.json`, `exp/out/figs/` | record |
| V-A | six value/id width pairs (int8/16/32 x int32/64): the sign holds on all six at 6,969, 44,606 and 412,875 rows and does not at 197, which is the region the floor excludes | `exp/layout_sensitivity.py` | `exp/out/layout.json` | record |
| V-A | one instance, two engines: DuckDB reads the candidate list by zone map and never chooses its ART for a range predicate; SQLite's B-tree counting costs 0.137 of the scope scan at 44,606 rows and materialising 1.51, because a B-tree returns identifiers to dereference | `exp/sql_same_instance.py` | `exp/out/sql_same_instance.json` | record |
| V-A, Tab. II | end-to-end p50 at 996,298 lines: band 28.7, scope 23.6, routed 27.0, full 7,260 us; 42,116 flips, 0 missed, 0 extra, identical flip sets 300/300; n_rules 1,000, edits_by_kind cap 316 / pair 251 / rel 33 | `exp/tab2_main.py` | `exp/out/tab2_main.json` | assert |
| V-A, Tab. I | one instance, one engine, two band designs: exact b-tree at 178 us (1.01x the scope) against lossy BRIN at 1,455 / 532 / 417 / 838 us for 1 / 4 / 16 / 64 pages per range (8.3x to 2.4x), index 528 / 144 / 48 / 24 KB; BRIN is read only with the code b-tree dropped | `exp/brin_same_instance.py` | `exp/out/brin_same_instance.json` | record (needs PostgreSQL 16) |
| IV-F, Prop. 4 | sigma maintenance priced in nesting order: the mask reads 2.8 ns per candidate, the update 8.1, both flat in n from k=300 to 150,000, so no term for sigma enters eq. (11) | `exp/sigma_selfpay.py` | `exp/out/sigma_selfpay.json` | record |
| — | the five stages end to end on the shipped synthetic corpus: 19,275 lines, 86 corrections, 6,342 flips, 0 missed and 0 extra; 12 of the 64 cap scopes at or above the 716-row guard, 8 of them routed to the band, 74 to the scope and 4 to the aggregate | `exp/synth_e2e.py` | `exp/out/synth_e2e.json` | assert — no CMS tables |
| VII, Internal | the third host: a two-vCPU Linux cloud guest (EPYC 9Y24, 4 GB, Python 3.12.11, numpy 1.26.4), seven processes of the 600-correction replay refitted per process -> `kappa` 0.226 (0.215-0.236), `Delta p` 120.9, floor 519 (484-589) and 1,031 (974-1,050); both floors lie inside the reference host's own 23 alternating fits (494-816; 786-1,349), `kappa` rises from 0.214 to 0.226 | `exp/third_host.py` (records: `exp/veto_duel_rot.py --batches 60 --rep K` run on that host), refit with `exp/alt600.two_lines` | `exp/out/vm_rot_0..6.json`, `exp/out/third_host.json` | record — the seven raw records were produced on that host; the script refits them here and reproduces the saved summary |
| VII, Internal | the third host's stream, checked not assumed: the 600 scopes (n) are identical to the recorded run in 600/600 corrections in all seven processes; the candidate count (k) is identical in 331/600 (median 98 against 97) — same scopes and same counts above the two floors, k not bit-identical | `exp/third_host.py` | `exp/out/third_host.json` (`stream`) | record |
| VI, Sect. 6.4 | the box of the marginal ranges against the 95% ellipse: over the 23 order-controlled fits rho(kappa, dp) = 0.59, over the seven fresh processes 0.99; at n = 1,200 the ellipse is 0.64 of the box, and the ellipse leaves the box past n = 8,883 (296 at the low end; 1,841 for the seven) — the centre line is minimax for any convex symmetric region, with excess c_B times the support function at g = (-n, 1) | `exp/ellipse.py` | `exp/out/ellipse.json` | derived — covariance (ddof = 1) of the (kappa, dp) pairs in `exp/out/alt600.json` and `exp/kappa_runs.json`, chi = sqrt(chi2.ppf(0.95, 2)); no timing |
| I, Fig. 1 | the decision map on cells no fit has seen: one panel per bare layout of Table 7; 490 cells x 3 held-out instances per layout = 2,940 (n, k) cells scored by the tuple fitted on instance 0; 2,623 right (89.2%), 317 wrong; wrong cells pay 22.8 of 617.0 ms (3.7%); per layout 77.8-98.8% | `exp/fig_decision.py` | `exp/out/decision_map.json`, `exp/out/figs/fig_decision.{pdf,png}` | derived - counts of tB(k) < tR(n) against dp + k < kappa n in `exp/n0_holdout/n0_holdout.json`; no timing |
| VI-F, end to end | the break-even grid: four arms (R, fixed B with the probe inside the clock, probe-first, veto-first) and four stage clocks (probe Q, verification+emit for each path, support write-back) on 28 cells = 4 published scopes x empty / masked / flip / mixed x sparse / dense, in one store of 3,253,957 rows, three processes of 60 repetitions, arm order reshuffled inside every repetition, state reset outside the clock; plus one value edit rekeyed on both layouts and a one-code index build. Headline p50 (us, one clock, second host, two vCPUs): empty band 4.2->2.7, 5.6->2.7, 10.3->2.7, 63.4->2.9; T_B/T_R at 401 rows 1.12-1.23 on every non-empty cell; at 6,969 rows 0.93-0.95 sparse against 1.17-1.27 dense; at 44,606 rows 0.70-0.89 against 1.05-1.26; at 412,875 rows 0.51-0.60 sparse and 0.80-0.92 dense; one value edit 4.0 us on path R against 18.1 ms on the flat sorted array (4,500x); one code's index 9.7 ms for 412,875 rows, the store index 1.42 s and 104.1 MB for 3,253,957 rows (32 B per row). The shipped `exp/out/e2e_breakeven.json` aggregates three clean processes (order seeds 1-3, 60 reps, 40 stage reps each), 28 cells, zero contaminated. | `exp/e2e_breakeven.py` | `exp/out/e2e_breakeven.json`, `exp/out/e2e_breakeven_p{1,2,3}.json` | record |
| VI-F, correctness | cross-batch support state, five witnesses: X1a support 2->1 leaves the verdict unchanged and the second batch flips; X1b a stale sigma (no write-back) misses those flips; X2 10->20->10 in one batch (net delta empty, step deltas not); X3 unit == new cap no flip, new+1 and old cap flip, old+1 not; X4 a claim dated before the new version's eff is not re-judged. 5 / 5 | `tests/test_cross_batch.py` | `exp/out/cross_batch.json` | assert |
| VI-F | the closed loop: one store of 1,394,553 rows, 12 codes (4 scopes x 3 shapes), one correction sequence of 144 corrections in 12 rounds, value edits at 0 / 2 / 16 per trace (0 / 1.4% / 11.1%); four arms R / B / PF / VF, 3 processes x 12 reps, oracle every batch (1,728 checks per process, 0 mismatches); trace totals (ms) zero 200.2 / 222.5 / 206.8 / 198.6, low 196.6 / 230.8 / 218.4 / 208.3, high 191.4 / 384.7 / 355.8 / 352.5; only VF is below R at zero, by 0.8% at the median process (0.2-2.7% in the three processes, against a 23% spread of R's three process totals around their median (227.4, 200.2 and 181.6 ms)); at 1.4% edits every routed path is 6-17% above R; re-key 9.5 ms against 2.4 us (reference host, 1,394,553 rows) | `exp/closed_loop.py` | `exp/out/closed_loop.json`, `exp/out/closed_loop_percode.json` | assert (structure) + record (timings) |
| VI-F | the held-out CMS quarter: the frozen order-controlled tuple (kappa 0.21433, dp 127.397, probe 3.0 us = 88 rows) on 2026 Q3 practitioner PTP (2,325,598 pairs, 17,672 codes, 2,633,389 raw rows) plus the 2026 Q1 MUE season (15,060), n_l 2,848,086, 600 corrections x 3 replays; agreement 84.5% (pooled 84.2%) against 86.8% (pooled 86.0%) for the same frozen tuple in-sample on its own quarter (leave-one-process-out refits per process: 81.0% / 82.3%), extra 4.20% / 3.31%, composed fixed 12,277 / 11,969 us; median-replay errors 57/36 held-out and 46/33 in-sample; the frozen tuple over-admits the band (94 of 600 choices against 73-81 wins) | `exp/heldout_cms.py` | `exp/out/heldout_cms.json`, `exp/out/heldout_rot_0..2.json` | assert (structure) + record (timings) |
| VI-F, T1-5 | criterion against a fixed cutoff k/n < 0.25 on 2,940 held-out cells: criterion 2,623 right (89.22%), regret 3.702%; cutoff 2,587 (87.99%), regret 5.208%; b=286, c=250, net 36, exact two-sided McNemar p=0.1305; reported as same accuracy class, not a significant win | `exp/r46_analyses.py` | `exp/out/r46_analyses.json` | derived |
| VI, T2-1a | cross-implementation transfer: rows fit the tuple on that layout, columns score that layout's 490 held-out (n,k) cells; diagonal mean 89.2%, off-diagonal mean 79.3% (range 54.5-95.3) | `exp/r46_analyses.py` | `exp/out/r46_analyses.json` | derived |
| VI-F, T2-1b/1c | obligations: on 28 cells full B wins 16; removing probe 17 (flip 1), removing write-back 17 (flip 1), verification-only 23 (flip 7); policy over 600 corrections: 430 veto, 170 probe, 0 admit; 74 end on band, 9 inside veto; VF 1.05x, PF 1.16x the fixed scan | `exp/r46_analyses.py` | `exp/out/r46_analyses.json` | derived |
| VI-F, App. Tab. A3 | SQLite 3.53.1 whole obligation: 3,253,957 rows, 12 cells (401 / 6,969 / 44,606 / 412,875 x masked/flip/mixed), 3 processes x 30 paired reps, audit INSERT + verdict UPDATE + commit inside the clock; checks pass 12/12, band faster 12/12, B/R 0.20-0.80 at p50, p99 max 0.982; at 401 rows B/R 0.51-0.80 where the NumPy controlled replay is 1.12-1.23 | `exp/sqlite_obligation.py` | `exp/out/sqlite_obligation.json` | stored run (record) |
| VI-F, App. Tab. A3 | PostgreSQL 16.4 whole obligation on the same 3,253,957-row store and transaction, 12 cells, 3 processes x 10 paired reps, synchronous_commit=off: checks 12/12, band wins 12/12, B/R 0.12-0.88 at p50 (401: 0.56-0.83), p99 max 0.875 | `exp/pg_obligation.py` | `exp/out/pg_obligation.json` | stored run (record; structure asserted) |
| VI-F, App. Tab. A1 (second programme) | DME Supplier Services MUE second-programme timing: same 4->6 cap move (2024 Q2 -> Q3), three scopes A6534 (n=441, k=37, 20 flips), A6533 (n=2,097, k=69, 53 flips), A6530 (n=10,262, k=1,009, 598 flips); published S,K expanded evenly to claim lines; 3 processes x 60 paired reps; T_B/T_R 1.18 / 1.11 / 1.04, R wins 3/3; fit F_R 25.77 us, c_R 3.18 ns/row, F_B 32.15 us, c_B 28.80 ns/claim, kappa 0.110, dp 221.4, n0 2,006 rows (vs 0.214 / 127 / 594 on Practitioner load); model predicts R at all three, margins 209.7 / 58.9 / 97.7 candidate-equivalents | `exp/e1_dme_boundary.py` | `exp/out/e1_dme_boundary.json` | stored run (record; structure asserted) |
| VI-E, T2-2b | certificate coverage on all moving codes and the held-out season: 29 ever-moving codes, 18 carried / 11 not (9 absent, 2 national-only); 25 increasing, 16 carried; 98 baseline-relative increases: 13 certified empty on 3 codes (0562T, 21085, G0465), 27 undecided / 8 codes, 23 inside on mean / 5 codes, 35 unobserved / 9 codes; held-out 2026 Q1 MUE 16 increases: 2 empty, 4 undecided, 4 inside, 6 unobserved, 0 non-empty false empty; PTP 2026 Q3 2,325,598 pairs, 13,308 PTP codes, 15,060 MUE codes, 17,672 code universe; FM-1 expansion over five consecutive transitions of six MUE releases: 53 upward edits on 53 codes, 3 empty (same codes), 8 undecided, 5 inside, 37 unobserved, 16 carried / 3 certified, 0 non-empty false empty; second public programme, DME Supplier Services MUE (12 quarterly releases, 2024 Q1-2026 Q4): 32 upward edits between positive caps on 32 codes (15 zero-to-positive introductions excluded), CY2024 DME by Supplier and Service 20,271 supplier-code rows over 14 carried codes with S-K+1<l (K = claims): 1 empty (A7021), 9 undecided, 4 inside on mean, 0 forced overtake, 18 unobserved, 0 carried codes with a mean inside certified empty | `exp/certificate_coverage.py`, `exp/fm1_heldout_seasons.py`, `exp/fm1_dme_programme.py` | `exp/out/certificate_coverage.json`, `exp/out/fm1_heldout_seasons.json`, `exp/out/fm1_dme_programme.json` | derived (counts) |

| VI-F, Table 9 bottom | second relative-score generator (float score, rule s > lambda, no cap; 0.80 -> 0.40; standing 0.60; densities 0.060 / 0.300): same 4 scopes x 3 shapes x 2 densities, 24 non-empty cells; band wins 5/24 (44,606 sparse 0.90-0.96; 412,875 masked/mixed sparse 0.97), 412,875 dense 2.63-3.18x, 401 all 1.25-1.40x; empty p50 9.6->7.2, 12.1->7.3, 18.9->6.6, 115.7->8.6 us | `exp/second_generator.py` | `exp/out/second_generator.json`, `exp/out/second_generator_p{1,2,3}.json` | stored run (record; structure asserted) |
| VI-F, Eq. (9) second generator | fit on a verification-only sweep (kappa 0.031, dp 251, c_R 0.000392 us/row, c_B 0.01247 us/cand; R2 0.999): 328/340 held-out (n,k) cells right (96.5%), against 265/340 (77.9%) for cutoff k/n < 0.25; b=63, c=0; criterion regret 0.71% vs 30.75% | `exp/second_generator_criterion.py` | `exp/out/second_generator_criterion.json` | stored run (counts asserted) |

| VI-F, App. Tab. A3 (durability on) | SQLite durability on (journal_mode=DELETE, synchronous=FULL) on all 12 Table 10 cells, same 3,253,957-row store and 3 x 30 protocol: 12/12 band wins at p50, full B/R 0.72-0.97 (401/mixed 0.51 -> 0.96; 412,875/masked 0.32 -> 0.72); durability off moves B/R by up to 0.57 points in favor of the band; p99 reverses in two 401-row cells (1.09x); checks pass | `exp/sqlite_durability.py` | `exp/out/sqlite_durability.json` | stored run (record; structure asserted) |
| VI, Tab. 7 brackets | 95% process bootstrap over the 23 leave-one-process-out processes (2,000 resamples, seed 20261229): always-R acc 85.8 [84.0, 87.6], reg 5.15 [4.15, 6.13]; always-B 14.2 [12.4, 16.1], 29.31 [28.24, 30.41]; cutoff 0.25 52.8 [52.1, 53.6], 11.38 [10.80, 11.96]; criterion 82.3 [81.0, 83.7], 5.57 [4.75, 6.39]; 2,940-cell paired difference criterion minus cutoff +1.22 points, cell bootstrap 95% CI [-0.34, +2.76], 18 clusters [-3.39, +6.09], exact McNemar p = 0.131 (286 vs 250 discordant) | `exp/table7_ci.py` | `exp/out/table7_ci.json` | recomputed from the stored logs |

| VI, Tab. 7 net time + deployment totals | net time charges the probe only where the criterion routes to the band (sum T_chosen - sum T_R over sum T_R: +1.1% calibration, +0.9% held-out, +0.4% LOO); over always-scope the veto-first router pays +5.3% / +4.6% and the probe-first router +16.4% / +15.5% (`heldout_cms.json` totals: 13,928.6 / 12,600.7 / 11,968.8 us calibration, 14,178.1 / 12,842.4 / 12,277.1 us held-out) | `exp/heldout_cms.py` -> `exp/out/heldout_cms.json` |
| VI, App. Tab. A16 (Sect. A.17) | 480-cell calibration grid of F (8 n x 10 k x 6 layouts): band won 374; s = 0.25 attains the maximum fit accuracy 91.25% (438/480) with the tied ratio on the band side; strict k/n < 0.25 scores 89.17%; 36 cells at k/n = 0.25 | `exp/table480_cutoff.py` -> `exp/out/grid480.json` |
| VI, Tables 8-10; App. Tab. A11 | one-key reconciliation against the printed PDF: Table 8 four scope-size buckets; Table 9 four baselines x three calibration sets (5,400 / 1,800 / 13,800; ties 1 / 3 / 4); Table 10 all 25 external scopes and summary (20 scored: criterion 18/20, cutoff 18/20; point 20/25 vs 21/25; 5 dagger scopes); Appendix Table A11 seven-NDC SDUD ledger (17 scored: crit 16, cut 17; A5 prefixes n1/n2/n3) | `exp/reconcile_tables.py` | `exp/out/p2_r6_tail.json`, `exp/out/m6_scopes.json`, `exp/out/m6_ndc_ledger.json` | assert (exit status) |
| VI, Table 8 (held-out populations) | reconciles the two held-out populations behind cutoff 0.25: 2,940 held-out (n,k) cells (cutoff 88.0%, criterion 89.2%) and 13,800 replay decisions (cutoff 52.8%, criterion 82.3%); names the three evaluation objects | `exp/heldout_reconcile.py` | `exp/out/heldout_reconcile.json` | assert (exit status) |

## What the artifact does not contain

1. **The corpus.** 27 CMS files, ~250 MB, fetched and SHA-256-verified by
   `data/fetch.py` against `data/manifest.csv`. The PTP and MUE tables carry CPT
   content that is AMA property, so they are not redistributed. What does ship
   is a second, complete instance that needs neither: `data/synth/` (19,275
   claim lines, 200 codes, 24 cap rules, 36 pairs, 86 corrections), generated
   by `data/synth/make_corpus.py` from one seed and free of CMS content. It is
   the corpus `exp/synth_e2e.py` runs the five stages on, and the one the paper
   points a reader at.
2. **The ~10 GB utilisation release.** `exp/utilization.py` and
   `exp/empty_cases.py` read it; `exp/utilization.json` is the reference run over
   its 9.78M rows, shipped in its place.
3. **Nothing, for the tables.** `certis.py` ships at the tree root and the
   prototype that drives it ships under `exp/prototype/` (`w12/run_w12.py`,
   `w8/`), so Table II, Table III and the phase split of Sect. V-E are
   re-timable from a clean checkout: `exp/e2e_repro.py`,
   `exp/fullpath_band_vs_scan.py`, `exp/bigscope.py` and
   `exp/masked_pipeline.py` find the prototype without any environment
   variable. `masked_pipeline.py` is the pipeline cell of Sect. V-A: it runs
   all five stages -- mask, dedup, overlay, selector -- at the four published
   per-code scope sizes, which is what makes Table II (401 rows) and the
   six-density sweep (up to 412,875) points on one curve instead of two
   objects. It prints 1.29x / 0.95x / 0.54x / 0.52-0.63x the scan; the first
   three repeat to 2%, the last is given as an interval for that reason. What is not shipped is the ingestion
   path that built the corpus store from the raw CMS downloads -- it is not
   needed, because the stores those three scripts build are synthetic and
   self-contained.

## The restricted-IVM remark, stated so it can be falsified

The paper says in two places (Sect. VI-B and the closing line of the IVM
paragraph in Sect. VIII) that the masked band is bag-semantics IVM's counting
algorithm restricted to a threshold delta. It is stated as an identity, not
proved, and this note records what would break it, because a claim nobody can
falsify is not worth printing:

* **The restriction.** The engine's delta is unconditional: every group whose
  count moved. The band's delta is `|c_new - c_old| >= delta`. Drop the
  restriction and the two objects coincide; that is why the equality is
  "restricted to a threshold delta" and not "equivalent to IVM".
* **What has to hold.** For every group, the counting algorithm's per-group
  state is the count itself, so a mask over counts computed on the read side
  yields the same verdict set as the engine's delta filtered by the same
  threshold. A band whose state were not the count -- a min/max sketch, a
  Bloom filter -- would not carry the identity, and neither would a rule whose
  verdict is not a monotone function of one group's count.
* **Where the numbers are.** `exp/ivm_h2h/` (engine, 1,486 ms rebuild, 137.2 us
  deliver, 153.4 us certify, 9.3 us floor) and `exp/path_r_h2h/` (path R 9.5 us,
  band 13.7 us on the same instance) are the two files the four-arm table is
  built from; the task-matched ratios, 10.0x and 11.2x, are arithmetic on those
  four numbers (137.2/13.7 and 153.4/13.7), not new measurements.

**How it would be falsified.** A run in which the band's masked verdict set
differed from the engine's delta on the same corrections, at the same threshold,
would falsify it. We have not run that comparison on the engine arm: the
identity is stated, and the falsification is left open and cheap. It is not
checked by any row in the table above, and it is not asserted by
`reproduce.py`.
