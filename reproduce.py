#!/usr/bin/env python
"""Re-derive every number in the paper, and fail loudly if one moved.

    python reproduce.py             everything (needs the 27 CMS files)
    python reproduce.py --no-data   only what takes no corpus: the eleven
                                    witnesses, the boundary arithmetic and the
                                    pipeline end to end on the shipped corpus
    python reproduce.py --synthetic only the last of those, on its own: the
                                    five stages over data/synth, no CMS tables

Two kinds of check, deliberately separated:

  assert    deterministic given the inputs.  Row counts, pair counts, the
            number of distinct MUE caps, how many of the 49 threshold
            placements give a zero band, the kappa/n_0 arithmetic.  A mismatch
            is a bug in the paper or in this code, and the exit status is 1.

  record    timings.  Printed next to the paper's values, never asserted: they
            are a property of the host, and the paper says so.  See README.
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable or "python"
TOL = 1e-6

# dotted paths with list indices, the same syntax _make_artifact.py writes
TOKEN = re.compile(r"[^.\[\]]+|\[\d+\]")


def v_of(tree, path):
    """Resolve `configs[0].kappa` against a parsed json document."""
    cur = tree
    for part in TOKEN.findall(path):
        if part.startswith("["):
            idx = int(part[1:-1])
            cur = cur[idx] if isinstance(cur, list) and len(cur) > idx else None
        else:
            cur = cur.get(part) if isinstance(cur, dict) else None
    return cur


# --------------------------------------------------------------------------
# assertion walker
# --------------------------------------------------------------------------
def compare(expect, actual, path, fails):
    """Walk `expect` against `actual`; leaves compare with a relative tolerance."""
    if isinstance(expect, dict):
        if not isinstance(actual, dict):
            fails.append("%s: expected an object, got %r" % (path, type(actual)))
            return
        for k, v in expect.items():
            if k not in actual:
                fails.append("%s.%s: missing" % (path, k))
                continue
            compare(v, actual[k], "%s.%s" % (path, k), fails)
        return
    if isinstance(expect, list):
        if not isinstance(actual, list) or len(actual) != len(expect):
            fails.append("%s: list shape differs" % path)
            return
        for i, (e, a) in enumerate(zip(expect, actual)):
            compare(e, a, "%s[%d]" % (path, i), fails)
        return
    if isinstance(expect, bool) or isinstance(actual, bool):
        ok = expect == actual
    elif isinstance(expect, (int, float)) and isinstance(actual, (int, float)):
        ok = abs(expect - actual) <= TOL * max(1.0, abs(expect))
    else:
        ok = expect == actual
    if not ok:
        fails.append("%s: expected %r, got %r" % (path, expect, actual))


def run(name, argv, cwd):
    print("\n$ %s" % " ".join(argv))
    r = subprocess.run(argv, cwd=cwd)
    if r.returncode != 0:
        print("-- %s exited %d" % (name, r.returncode))
    return r.returncode == 0


def have_data():
    man = os.path.join(ROOT, "data", "manifest.json")
    if not os.path.exists(man):
        return False, "no data/manifest.json"
    rows = json.load(io.open(man, encoding="utf-8"))
    base = os.environ.get("CERTIS_DATA") or os.path.join(ROOT, "data")
    missing = []
    for r in rows:
        rel = r["path"][len("data/"):] if r["path"].startswith("data/") else r["path"]
        if not os.path.exists(os.path.join(base, rel)):
            missing.append(r["path"])
    if missing:
        return False, "%d of %d files missing under %s (run data/fetch.py)" % (
            len(missing), len(rows), base)
    return True, "%d files present under %s" % (len(rows), base)


def main():
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-data", action="store_true",
                    help="skip everything that needs the CMS tables")
    ap.add_argument("--synthetic", action="store_true",
                    help="run only the pipeline on the shipped synthetic corpus")
    a = ap.parse_args()

    ok = True

    # The synthetic corpus: 19,275 lines, 86 corrections, no CMS content.  It
    # is the one block that exercises all five stages without a download, so it
    # runs under both entry points; --synthetic exists for the reviewer who
    # wants only this.  Under a second, and asserted.
    if a.synthetic:
        print("=" * 72)
        print("the five stages on data/synth -- no CMS tables")
        print("=" * 72)
        ok &= run("synth_e2e", [PY, os.path.join("exp", "synth_e2e.py")], ROOT)
        return 0 if ok else 1

    print("=" * 72)
    print("witnesses and arithmetic -- no corpus needed")
    print("=" * 72)
    ok &= run("test_theorems", [PY, os.path.join("tests", "test_theorems.py")], ROOT)
    ok &= run("cap_endpoint", [PY, os.path.join("tests", "test_cap_endpoint.py")], ROOT)
    # Two batches in a row: batch 1 moves a support count without moving the
    # verdict, batch 2 removes the last support and must flip.  A store that
    # writes back only its Boolean verdict passes every single-batch test and
    # misses those flips; X1b is that counterfactual.  X2-X4 add the in-batch
    # cancel, the cap endpoints on this axis, and the rule version's effective
    # range.  Five witnesses, no timing, no corpus.
    ok &= run("cross_batch", [PY, os.path.join("tests", "test_cross_batch.py")], ROOT)
    ok &= run("boundary", [PY, os.path.join("exp", "boundary.py")], ROOT)

    print("\n" + "=" * 72)
    print("the five stages on data/synth -- no CMS tables")
    print("=" * 72)
    ok &= run("synth_e2e", [PY, os.path.join("exp", "synth_e2e.py")], ROOT)

    if a.no_data:
        print("\n--no-data: skipping the corpus-dependent steps")
    else:
        ready, why = have_data()
        print("\ncorpus: %s" % why)
        if not ready:
            print("cannot run the corpus steps; see README")
            ok = False
        else:
            for script in ("degree.py", "regime_bc.py", "delta.py", "cheap.py",
                           "utilization.py", "empty_cases.py"):
                ok &= run(script, [PY, os.path.join("exp", script)], ROOT)

            # Sect. VI-F, the held-out CMS quarter: the frozen order-controlled
            # tuple scored on a rule version and season it never saw (four
            # 2026 Q3 practitioner PTP shards and the 2026 Q1 MUE file, in
            # data/manifest.json).  The paper's record is three replays
            # (exp/out/heldout_rot_0..2.json, reduced in exp/out/heldout_cms.json);
            # this is one replay, and --out keeps the curated files intact.
            ok &= run("heldout_cms", [PY, os.path.join("exp", "heldout_cms.py"), "run",
                                      "--rep", "99",
                                      "--out", os.path.join("exp", "out", "_repro_heldout_rot.json")], ROOT)
            ok &= run("certificate_coverage", [PY, os.path.join("exp", "certificate_coverage.py")], ROOT)
            ok &= run("fm1_heldout_seasons", [PY, os.path.join("exp", "fm1_heldout_seasons.py")], ROOT)
            ok &= run("fm1_dme_programme", [PY, os.path.join("exp", "fm1_dme_programme.py")], ROOT)

    # Table VII and the decision line of Sect. V-E, from numbers already stored:
    # n0_holdout/analyze.py reduces the corrected bare-layout measurement to the
    # summary Table VII prints, probe_rows.py re-expresses the rank probe in the
    # units of (6), and dline.py solves (6) for the decision term.  None of the
    # three re-times anything, so they belong to the corpus-free set.  To re-time
    # the six layouts instead of reading the stored run, see exp/n0_holdout
    # (needs a JDK; about 90 s).
    print("\n" + "=" * 72)
    print("Table VI, the probe rows, and the decision line -- no corpus needed")
    print("=" * 72)
    ok &= run("n0_holdout/analyze", [PY, os.path.join("exp", "n0_holdout", "analyze.py")], ROOT)
    ok &= run("n0_robust/probe_rows", [PY, os.path.join("exp", "n0_robust", "probe_rows.py")], ROOT)
    ok &= run("n0_impl/dline", [PY, os.path.join("exp", "n0_impl", "dline.py")], ROOT)

    # The three routing policies over the 600 corrections (Sect. V-D): a
    # composition of the recorded arms with the calibrated tuple, not a timing,
    # so it is corpus-free and its three counts are asserted below.
    ok &= run("policy600", [PY, os.path.join("exp", "policy600.py")], ROOT)
    ok &= run("tab2_main", [PY, os.path.join("exp", "tab2_main.py")], ROOT)

    # The criterion as a calculator (Sect. V-E, one sentence in the Conclusion):
    # your counts in, the arm and the floor out.  Deterministic, so its one
    # worked cell is asserted below like any other count.
    ok &= run("scope_calculator", [PY, os.path.join("exp", "scope_calculator.py"),
                                   "--n", "3000", "--k", "200",
                                   "--out", os.path.join("exp", "out", "scope_calc.json")], ROOT)

    # The build triple goes first among the timing blocks, before grid80 and
    # store_size have allocated their stores.  On a box that has just walked
    # several gigabytes the two compactions converge -- `compress` is
    # bandwidth-bound and the boolean index is not -- and the spread this block
    # exists to measure shrinks from 0.32-1.08 to 0.26-0.72.  That is a real
    # property of the measurement, not noise, and the honest place to take it is
    # on the idle box.
    print("\n" + "=" * 72)
    print("Sect. V-A, the build triple, on the idle box")
    print("=" * 72)
    ok &= run("build_triple", [PY, os.path.join("exp", "build_triple.py"),
                               "--reps", "25",
                               "--out", os.path.join("exp", "out", "_repro_build_triple.json")], ROOT)

    # The build triple: the same store, with the mask and the probe removed, so
    # the primitive choice can be priced on its own.  Sect. V-A quotes these
    # numbers beside the pipeline's and the two are different instruments; a
    # script per instrument is the only way to keep that straight.
    for label, script, args in (
            ("Sect. V-A, the two primitives and the crossover", "prim_cost.py",
             ["--out", os.path.join("exp", "out", "_repro_prim_cost.json")]),
            ("Fig. 2, the ratio against scope", "fig_ratio.py",
             ["--out", os.path.join("exp", "out", "_repro_fig_ratio.json"),
              "--figdir", os.path.join("exp", "out", "_repro_figs"),
              "--no-copy"])):
        print()
        print("=" * 72)
        print(label)
        print("=" * 72)
        ok &= run(script[:-3], [PY, os.path.join("exp", script)] + args, ROOT)

    # The build, the engines, the widths: three blocks added for the earlier
    # revision.  masked_pipeline re-times (recorded, not asserted); the two
    # engine and width blocks need duckdb / sqlite3 from the standard library.
    for label, script, args in (
            ("Sect. V-A, the pipeline under eight builds", "masked_pipeline.py",
             ["--reps", "15", "--sweep-reps", "7",
              "--out", os.path.join("exp", "out", "_repro_masked15.json")]),
            ("Sect. V-A, one instance and two engines", "sql_same_instance.py",
             ["--reps", "15",
              "--out", os.path.join("exp", "out", "_repro_sql_same.json")]),
            ("Sect. V-A, six width pairs", "layout_sensitivity.py",
             ["--reps", "15",
              "--out", os.path.join("exp", "out", "_repro_layout.json")])):
        print()
        print("=" * 72)
        print(label)
        print("=" * 72)
        ok &= run(script[:-3], [PY, os.path.join("exp", script)] + args, ROOT)

    # Prop. 4: what sigma maintenance costs, measured in nesting order so each
    # delta is one more pass over the same identifiers.  Re-times, so recorded.
    print("\n" + "=" * 72)
    print("Prop. 4, sigma maintenance priced by stage (re-times)")
    print("=" * 72)
    ok &= run("sigma_selfpay", [PY, os.path.join("exp", "sigma_selfpay.py"),
                                "--reps", "9",
                                "--out", os.path.join("exp", "out", "_repro_sigma_selfpay.json")], ROOT)

    # The pipeline at the published scope sizes: the cell Sec. V-A and Sec. V-D
    # are two ends of.  fullpath_band_vs_scan times the five stages at 401 rows,
    # bigscope times bare paths up to 412,875; this runs the five stages --
    # mask, dedup, overlay, selector -- at all four published sizes, so the two
    # are points on one curve rather than two objects.  It re-times, so it is
    # recorded and not asserted.
    print("\n" + "=" * 72)
    print("Sec. V-A, the pipeline at the published scope sizes (re-times)")
    print("=" * 72)
    # --out sends the re-run to a scratch file.  Without it this step overwrote
    # the curated exp/out/masked_pipeline.json, so every smoke run replaced the
    # numbers the paper prints with one draw from a ±2%-per-cell distribution
    # and the record stopped matching Sect. V-A.
    ok &= run("masked_pipeline", [PY, os.path.join("exp", "masked_pipeline.py"),
                                  "--reps", "13",
                                  "--out", os.path.join("exp", "out", "_repro_masked.json")], ROOT)

    # The two-protocol replay of Sect. V-D: alt600.py reduces the 30 stored
    # per-process run records (7 recorded-order, 23 alternating-order) to the
    # per-correction verdicts and the tuple the paper prints.  It re-times
    # nothing, so it belongs to the corpus-free set; exp/out/alt600.json is
    # asserted below, which is what makes "kappa = 0.214, n_0 = 959" checkable.
    # The 80-cell calibration grid and the store-size confound.  Both re-time
    # the pipeline, so their ratio fields go to `recorded`; what is asserted is
    # the structure -- the grid's shape, the delta-completeness of every cell,
    # and the monotonicity of the confound.
    print("\n" + "=" * 72)
    print("Sect. V-E, the 80-cell grid and the store-size confound")
    print("=" * 72)
    # --out keeps the curated out/grid80.json intact: a low-repetition re-run
    # is a smoke test of the harness, not a replacement for the stored record,
    # and the cell-level agreement it prints moves by +-2 cells between runs.
    ok &= run("grid80", [PY, os.path.join("exp", "grid80.py"), "--reps", "5",
                        "--out", os.path.join("exp", "out", "_repro_grid80.json")], ROOT)
    # The fixed-|D| grid behind Fig. 1 (left) and the density edge of Sect. V-D.
    # Its store is built once and every cell shares it, so n is the only thing
    # that moves between two columns; grid80.py above builds one store per
    # scope and therefore cannot answer the same question.  --out keeps the
    # curated record, whose sign counts are what the text prints.
    # Sect. V-A's four scopes at five store sizes.  The four published numbers
    # are a slice at 1.39e6 rows; this asks how much of the ratio is the store,
    # and it shares masked_pipeline's builder, arms and build rule so the
    # 1.39e6 case is a control and not a second experiment.
    ok &= run("scope_vs_D", [PY, os.path.join("exp", "scope_vs_D.py"), "--reps", "11",
                             "--out", os.path.join("exp", "out", "_repro_scope_vs_D.json")], ROOT)
    ok &= run("same_store", [PY, os.path.join("exp", "same_store.py"), "--reps", "11",
                             "--out", os.path.join("exp", "out", "_repro_same_store.json")], ROOT)
    ok &= run("store_size", [PY, os.path.join("exp", "store_size.py"),
                             "--out", os.path.join("exp", "out", "_repro_store_size.json")], ROOT)

    # Tables 8-10, one key.  Recomputes the four scope-size buckets (Table 8),
    # the four baselines on the three calibration sets (Table 9) and the 25
    # external scopes with m6_scopes.json (Table 10) from the shipped replay
    # logs, and checks every printed cell against exp/out/paper_tables.json
    # (the transcription of the submitted PDF).  No timing and no corpus, so it
    # runs in both modes; the two producers it re-runs are deterministic.
    print("\n" + "=" * 72)
    print("Tables 8-10 and m6_scopes.json, one key -- no corpus needed")
    print("=" * 72)
    ok &= run("reconcile_tables", [PY, os.path.join("exp", "reconcile_tables.py")], ROOT)
    # r81 adds Table 8 (two held-out populations) and the paired regret row of
    # Table 7; both are deterministic readers of the shipped records.
    ok &= run("heldout_reconcile", [PY, os.path.join("exp", "heldout_reconcile.py")], ROOT)
    ok &= run("table7_ci", [PY, os.path.join("exp", "table7_ci.py")], ROOT)

    print("\n" + "=" * 72)
    print("Sect. V-D, the 600 corrections under both protocols -- no corpus needed")
    print("=" * 72)
    ok &= run("alt600", [PY, os.path.join("exp", "alt600.py")], ROOT)

    print("\n" + "=" * 72)
    print("The r3 analyses: units, two grids, LOPO, zero output, build -- no corpus")
    print("=" * 72)
    # One unit for the candidate count: the day-level ceiling min(N, S/l) becomes
    # the line-level floor(S/l) against the conservative denominator N.  Reads the
    # per-move aggregates realband.py stored, so it needs no CMS file.
    ok &= run("units_bound", [PY, os.path.join("exp", "units_bound.py")], ROOT)
    # The two grids scored apart, with the time each wrong decision costs.
    ok &= run("grid_regret", [PY, os.path.join("exp", "grid_regret.py")], ROOT)
    # Leave-one-process-out over the 23 recorded series: fit on 22, score the 23rd.
    ok &= run("lopo", [PY, os.path.join("exp", "lopo.py")], ROOT)
    # Empty band against a nonempty, fully masked band, one store, one scope.
    ok &= run("zero_output", [PY, os.path.join("exp", "zero_output.py")], ROOT)
    # Build, space and the count at which the copy repays itself.
    ok &= run("build_amort", [PY, os.path.join("exp", "build_amort.py")], ROOT)

    # Sect. V-F, end to end and at break-even: four arms (scope recompute R,
    # fixed band B with the probe inside the clock, probe-first and veto-first
    # routing) and four stage clocks (probe, verification+emit for each path,
    # support write-back) on 28 cells -- the four published scopes x
    # empty / masked / flip / mixed x two band densities, one store of
    # 3,253,957 rows -- plus one value edit priced on both layouts.  The
    # paper's record is three processes of 60 repetitions
    # (exp/out/e2e_breakeven.json); this smoke run is one process of 4, it
    # re-times, and --out keeps it in _repro_e2e*.json.
    ok &= run("e2e_breakeven", [PY, os.path.join("exp", "e2e_breakeven.py"), "all",
                                "--processes", "1", "--reps", "4", "--stage-reps", "3",
                                "--out", os.path.join("exp", "out", "_repro_e2e.json")], ROOT)

    # Sect. VI-F, the closed loop: one correction sequence (144 corrections,
    # 12 rounds, 12 codes, one store of 1,394,553 rows) under value edits at
    # 0 / 2 / 16 per trace, four arms (R, B, PF, VF), with a re-key on the
    # flat sorted index for each edit.  The paper's record is three processes
    # of 12 repetitions (exp/out/closed_loop.json); this smoke run is one
    # process of 1, it re-times, and --out keeps it in _repro_cl*.json.
    ok &= run("closed_loop", [PY, os.path.join("exp", "closed_loop.py"), "all",
                              "--processes", "1", "--reps", "1", "--stage-reps", "1",
                              "--out", os.path.join("exp", "out", "_repro_cl.json")], ROOT)

    # ----------------------------------------------------------------------
    path = os.path.join(ROOT, "expected.json")
    if not os.path.exists(path):
        print("no expected.json; nothing to assert")
        return 0 if ok else 1
    exp = json.load(io.open(path, encoding="utf-8"))

    fails = []
    print("\n" + "=" * 72)
    print("assert: deterministic values")
    print("=" * 72)
    for rel, tree in sorted(exp.get("assert", {}).items()):
        fp = os.path.join(ROOT, rel)
        if not os.path.exists(fp):
            if a.no_data:
                print("%-24s skipped (no corpus)" % rel)
                continue
            fails.append("%s: not produced (was the step skipped?)" % rel)
            continue
        got = json.load(io.open(fp, encoding="utf-8"))
        before = len(fails)
        compare(tree, got, rel, fails)
        print("%-24s %s" % (rel, "ok" if len(fails) == before else "MISMATCH"))

    print("\n" + "=" * 72)
    print("record: host-dependent, printed not asserted")
    print("=" * 72)
    print("  %-42s %-12s %s" % ("value", "recorded", "this host"))
    for rel, tree in sorted(exp.get("recorded", {}).items()):
        fp = os.path.join(ROOT, rel)
        if not os.path.exists(fp):
            print("%-24s absent -- run %s to record this host's values"
                  % (rel, rel[:-5] + ".py"))
            continue
        got = json.load(io.open(fp, encoding="utf-8"))
        for k in sorted(tree):
            v = v_of(got, k)
            if v is None:
                # The key is not in the stored file.  Printing an empty column
                # here is how four stale keys survived a release: the table
                # looked like a host that had drifted, not like a typo.
                fails.append("%s: no key %r (stale key, or the producer "
                             "changed schema)" % (rel, k))
                print("  %-42s %-12s %s" % (k, tree[k], "*** NO SUCH KEY ***"))
                continue
            print("  %-42s %-12s %s" % (k, tree[k], v))

    if fails:
        print("\n%d assertion(s) failed:" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nall assertions hold")
    if not ok:
        # An assertion can hold while the block that produced its input exited
        # non-zero -- a missing optional dependency, a crashed driver.  Without
        # this line the log reads as a pass and the exit code says otherwise.
        print("but at least one block above exited non-zero; see the lines "
              "beginning '--'")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
