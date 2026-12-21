#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end break-even of scope recomputation and band retrieval.

What this file answers
----------------------
The paper prices two access paths for one retroactive cap correction on the
complete pipeline (probe, verify, mask, emit), but each measurement leaves
something outside the timed obligation: `masked_pipeline.py` resets the
support state between cells, `policy600.py` composes a policy's cost from
recorded arms instead of running it, and neither charges the state write-back
that the *next* correction depends on.  This file puts the whole obligation
inside one clock on one harness:

  R    scan the affected scope, mask by the maintained support count,
       emit the flip set, write back the support change of every band member
  B    probe the sorted (code, unit) key, gather the band, mask, emit, write
       back the support change (fixed B: the probe is inside the clock)
  PF   probe-first: pay the probe, count the band, route by Eq. (9), then run
       the chosen arm (the probe's candidate array is reused if B is chosen)
  VF   veto-first: answer Eq. (10) on |scope| alone first; probe only if not
       vetoed, then as PF
  OR   offline only: min(T_R, T_B) from the paired repetition, an upper bound
       on any policy, never a deployable arm

Every arm emits the same net delta and leaves the same support state behind;
both are asserted against a full recomputation of the disjunction before any
timing starts (a mismatch aborts the process).

Cells
-----
Four scopes, the published per-code beneficiary-day counts:
  s401 = 401 (a small scope, the replay's median), q1 = 6,969,
  med = 44,606 (the published median), q3 = 412,875 (the upper quartile).
Three outcomes, held apart because the arm ranking is not the same in them:
  empty   band empty (k = 0) -- nothing to gather, output empty
  masked  band non-empty, every member suppressed by another rule -> output
          empty, yet k lines are gathered and k support bytes are written
  flip    band non-empty, members flip -> output non-empty
  mixed   half the band flips, half is masked (the shape `masked_pipeline`
          builds: two rules on every code, one stricter standing cap)
Each non-empty class at two band densities: sparse 0.042 and dense 0.401 (the
ceiling's median and upper quartile).  One store holds every cell, one code
per cell, laid out as `masked_pipeline.build` lays it out (code of each line
drawn at random over the store, path R scans the code-clustered copy, path B
gathers through a scattered id space).

What is timed
-------------
Phase A (checks, untimed): each arm on the snapshot state; emitted delta
vs `masked_pipeline.ground_truth` (missed, extra), post-state support array
vs the expected update, fresh-flip count.
Phase B (totals, one clock per arm call): R, B, PF, VF, in a fresh random
order every repetition, state restored from snapshot between calls.
Phase C (components, one clock per stage): Q (probe alone), R_ve / B_ve
(verify + mask + emit, no probe, no write-back), MAINT (support write-back
alone).  T_R ~= R_ve + MAINT, T_B ~= Q + B_ve + MAINT; the sums are printed
next to the totals so the closure is visible.
Phase D (re-key): one value edit on a line of the store, timed on both
layouts: path R writes the line and its clustered copy (O(1)); path B must
move the key in its sorted array (np.delete + np.insert, Theta(|D|) for this
flat representation).  Reported as the share of value edits per correction at
which the saving, if any, is amortised away.

  python e2e_breakeven.py run --reps 60 --stage-reps 40 --order-seed 1 \
         --out out/e2e_breakeven_p1.json
  python e2e_breakeven.py agg --out out/e2e_breakeven.json \
         out/e2e_breakeven_p1.json out/e2e_breakeven_p2.json ...
  python e2e_breakeven.py all --processes 3 --reps 60 --stage-reps 40
"""
import argparse
import io
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import certis as C                                        # noqa: E402
import masked_pipeline as M                               # noqa: E402

CN, CO = M.CAP_NEW, M.CAP_OLD                             # 2, 4: a tightening
AUX = M.AUX_CAP                                           # 3: standing stricter cap
S_STAR = M.S_STAR                                         # 0 for a tightening
DELTA_SIG = 1 if S_STAR == 0 else -1                      # band members gain support
KAPPA = float(C.KAPPA)                                    # order-controlled record
DP = float(C.DP)
QROWS = float(C.QROWS)
N0_PRE = int(C.N0_PRE)                                    # 1,005: Eq. (10) floor

SCOPES = [("s401", 401), ("q1", 6969), ("med", 44606), ("q3", 412875)]
DENS = [("sparse", 0.042), ("dense", 0.401)]
SHAPES = ["empty", "masked", "flip", "mixed"]
ARMS = ["R", "B", "PF", "VF"]
STAGES = ["Q", "R_ve", "B_ve", "MAINT"]


# --------------------------------------------------------------------- plans
def make_plans(scopes=None, shapes=None, dens=None):
    scopes = SCOPES if scopes is None else [s for s in SCOPES if s[0] in scopes]
    shapes = SHAPES if shapes is None else list(shapes)
    dens = DENS if dens is None else [d for d in DENS if d[0] in dens]
    out = []
    for stag, n in scopes:
        for shape in shapes:
            if shape == "empty":
                out.append(dict(scope=stag, shape=shape, dens="zero", d=0.0,
                                n=n, tag="%s/empty" % stag))
            else:
                for dtag, d in dens:
                    out.append(dict(scope=stag, shape=shape, dens=dtag, d=d,
                                    n=n, tag="%s/%s/%s" % (stag, shape, dtag)))
    return out


# --------------------------------------------------------------------- store
def build_store(plans, seed=M.SEED):
    """One store, one code per cell.  Same layout as masked_pipeline.build,
    with the shape of each code set by its cell:
      empty   all units <= CN             (no line in (CN, CO])
      masked  every band member at CO     (violated by the standing AUX cap:
                                           support 1 -> the mask keeps none)
      flip    every band member at CN+1   (support 0 -> every non-overridden
                                           member flips)
      mixed   half at CN+1, half at CO
    """
    rng = np.random.default_rng(seed)
    n_c = [int(p["n"]) for p in plans]
    total = int(sum(n_c))
    code_of = np.repeat(np.arange(len(plans), dtype=np.int32), n_c)
    code_of = code_of[rng.permutation(total)]
    unit = np.ones(total, dtype=np.int16)
    for code, p in enumerate(plans):
        pos = np.flatnonzero(code_of == code)
        if p["shape"] == "empty":
            unit[pos] = rng.integers(1, CN + 1, len(pos)).astype(np.int16)
            continue
        k = int(round(p["d"] * len(pos)))
        pick = rng.choice(pos, size=min(k, len(pos)), replace=False)
        if p["shape"] == "masked":
            unit[pick] = CO
        elif p["shape"] == "flip":
            unit[pick] = CN + 1
        else:
            k_lo = k // 2
            unit[pick[:k_lo]] = CN + 1
            unit[pick[k_lo:]] = CO
        rest = np.setdiff1d(pos, pick, assume_unique=False)
        if len(rest):
            below = rest[rng.random(len(rest)) < 0.20]
            unit[below] = rng.integers(1, CN + 1, len(below)).astype(np.int16)
            over = rest[rng.random(len(rest)) < 0.12]
            unit[over] = rng.integers(CO + 1, 21, len(over)).astype(np.int16)

    n_groups = total // M.DAYS_PER_GROUP + 1
    gid = (np.arange(total, dtype=np.int32) // M.DAYS_PER_GROUP).astype(np.int32)
    c_line = np.argsort(code_of, kind="stable").astype(np.int32)
    c_ptr = np.zeros(len(plans) + 1, dtype=np.int64)
    np.cumsum(n_c, out=c_ptr[1:])
    inst = dict(unit=unit, amt=rng.uniform(10, 500, total).astype(np.float32),
                gid=gid, code=code_of, c_ptr=c_ptr, c_line=c_line,
                n_l=total, n_g=int(n_groups))
    override = rng.random(n_groups) < M.OVERRIDE_P
    store = C.Store(inst, override, build_index=True)
    ov = override[store.gid]
    sigma = ((store.unit > CO) & ~ov).astype(np.int8)
    sigma += (store.unit > AUX).astype(np.int8)
    sigma = np.where(ov, np.int8(-1), sigma).astype(np.int8)
    return store, sigma


# ---------------------------------------------------------------------- arms
def maintain(sigma, pos, sv, delta):
    """Support write-back for every band member: not only the flips.

    `sv` is the support value gathered for `pos` during the mask step; the
    gather is already paid there, so the write-back is a compare and a
    scatter.  Overridden lines (sv = -1) are left alone.
    """
    if pos.size == 0:
        return
    m = sv >= 0
    sigma[pos[m]] = sv[m] + np.int8(delta)


def mask_into_sv(sigma, src, cnt, buf, out):
    """Thm. 3's mask, identical work to `masked_pipeline.mask_into(how="fast")`,
    but the gathered support values are returned so the write-back reuses them
    instead of gathering them a second time."""
    if not cnt:
        return 0, None
    sv = sigma[src[:cnt]]                      # the specialised gather
    mk = buf.b1[:cnt]
    np.equal(sv, S_STAR, out=mk)
    keep = int(np.count_nonzero(mk))
    return M._compact(mk, src[:cnt], keep, out, "fast"), sv


def verify_emit_R(store, sigma, code, ov8, buf, how):
    kscan = M.scan_into(store, code, buf, how)
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def verify_emit_B(store, sigma, cand, ov8, buf, how):
    kscan = M.gather_into(store, cand, buf, "fast", how)
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def core_R(store, sigma, code, ov8, buf, delta, how):
    fresh, kscan, cnt, sv = verify_emit_R(store, sigma, code, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


def core_B(store, sigma, cand, ov8, buf, delta, how):
    fresh, kscan, cnt, sv = verify_emit_B(store, sigma, cand, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


def arm_R(store, sigma, code, ov8, buf, delta, how):
    return core_R(store, sigma, code, ov8, buf, delta, how)


def arm_B(store, sigma, code, ov8, buf, delta, how):
    """Fixed B: the probe is inside the clock."""
    cand = store.band_u(code, CN, CO)
    return core_B(store, sigma, cand, ov8, buf, delta, how)


def routed(store, sigma, code, ov8, buf, delta, veto, how_R, how_B):
    """PF (veto=False) and VF (veto=True): returns (fresh, path, k_seen, ks, cn)."""
    n = store.scope_len(code)
    if veto and KAPPA * n <= DP + QROWS:
        fresh, ks, cn = core_R(store, sigma, code, ov8, buf, delta, how_R)
        return fresh, "R", -1, ks, cn
    cand = store.band_u(code, CN, CO)
    k = int(len(cand))
    if k + DP < KAPPA * n:
        fresh, ks, cn = core_B(store, sigma, cand, ov8, buf, delta, how_B)
        return fresh, "B", k, ks, cn
    fresh, ks, cn = core_R(store, sigma, code, ov8, buf, delta, how_R)
    return fresh, "R", k, ks, cn


# -------------------------------------------------------------------- checks
def check_cell(store, sigma0, sigma, ov8, buf, code):
    """Correctness of one cell before any timing: delta completeness, exact
    flip set, and post-state support equal to the expected update."""
    gt = M.ground_truth(store, code)
    cand = store.band_u(code, CN, CO)
    sb = sigma0[cand]
    flip_pos = cand[sb == S_STAR].astype(np.int32)
    exp = np.sort(flip_pos)
    exp_sig = sigma0.copy()
    nv = cand[sb >= 0]
    exp_sig[nv] = (sigma0[nv] + np.int8(DELTA_SIG)).astype(np.int8)

    out = dict(gt_len=int(len(gt)), exp_len=int(len(flip_pos)),
               gt_eq_sigma=bool(np.array_equal(exp, gt)),
               state_changed=bool(not np.array_equal(exp_sig, sigma0)),
               arms={})
    how_R = M.build_rule(int(store.scope_len(code)))
    how_B = M.build_rule(int(len(cand)))
    for a in ARMS:
        sigma[:] = sigma0
        ov8[:] = 0
        if a == "R":
            fresh, ks, cn = arm_R(store, sigma, code, ov8, buf, DELTA_SIG, how_R)
            path, kseen = "R", None
        elif a == "B":
            fresh, ks, cn = arm_B(store, sigma, code, ov8, buf, DELTA_SIG, how_B)
            path, kseen = "B", int(len(cand))
        else:
            fresh, path, kseen, ks, cn = routed(store, sigma, code, ov8, buf,
                                                DELTA_SIG, veto=(a == "VF"),
                                                how_R=how_R, how_B=how_B)
        got = np.sort(buf.o2[:cn].astype(np.int32).copy())
        missed, extra = C.delta_complete(got, gt)
        out["arms"][a] = dict(
            missed=int(missed), extra=int(extra),
            set_eq=bool(np.array_equal(got, exp)),
            fresh_ok=bool(fresh == cn),
            state_ok=bool(np.array_equal(sigma, exp_sig)),
            path=path, k_seen=kseen, kscan=int(ks), flips=int(cn))
    sigma[:] = sigma0
    ov8[:] = 0
    ok = (out["gt_eq_sigma"] and all(
        v["missed"] == 0 and v["extra"] == 0 and v["set_eq"] and v["fresh_ok"]
        and v["state_ok"] for v in out["arms"].values()))
    out["ok"] = bool(ok)
    return out, cand


# ------------------------------------------------------------------- running
def run_block(jobs, reps, rng):
    """One clock per call; a fresh random arm order every repetition; `reset`
    restores the snapshot state before each call and is outside the clock."""
    for name, (call, reset) in jobs.items():
        reset()
        call()
        reset()
    out = {k: np.empty(reps, dtype=float) for k in jobs}
    for r in range(reps):
        order = [str(x) for x in rng.permutation(list(jobs))]
        for name in order:
            call, reset = jobs[name]
            reset()
            t0 = time.perf_counter()
            call()
            out[name][r] = (time.perf_counter() - t0) * 1e6
    for name, (call, reset) in jobs.items():
        reset()
    return out


def quiet_band(n=60):
    pool = []
    for _ in range(n):
        t0 = time.perf_counter()
        np.count_nonzero(M._REF >= 2048)
        pool.append(time.perf_counter() - t0)
    return M.null_band(pool), float(np.median(pool))


def rekey_bench(store, code, n_edits=9, delta=3):
    """One value edit, both layouts.

    R side: unit[lid] and its code-clustered copy (two scalar writes).
    B side: the (code, unit) key of the line changes, so the flat sorted
    arrays key_u / klid_u must move the entry (np.delete + np.insert).
    """
    n_l = store.n_l
    row_of_lid = np.empty(n_l, dtype=np.int32)
    row_of_lid[store.cline] = np.arange(n_l, dtype=np.int32)
    base = int(code) * C.BIG
    # sample lines of this code: non-overridden, currently at 3 or 4
    cand = store.band_u(code, CN, CO)
    pool = cand[~store.override[store.gid[cand]]]
    if len(pool) < n_edits:
        pool = np.flatnonzero(store.code == code)
    step = max(1, len(pool) // n_edits)
    sample = [int(x) for x in pool[::step][:n_edits]]

    t_r, t_b = [], []
    key_u = store.key_u
    klid_u = store.klid_u
    ok = True
    for lid in sample:
        u0 = int(store.unit[lid])
        u1 = u0 + delta if u0 <= CN + 1 else u0 - delta

        # ---- R side
        t0 = time.perf_counter()
        store.unit[lid] = u1
        store.unit_c[row_of_lid[lid]] = u1
        t_r.append((time.perf_counter() - t0) * 1e6)

        # ---- B side: the line was written by R's side above; its *index*
        # entry is still at the old key.  Re-key it, timed on its own.
        okey = base + u0
        t0 = time.perf_counter()
        lo = int(np.searchsorted(key_u, okey, "left"))
        hi = int(np.searchsorted(key_u, okey, "right"))
        j = lo + int(np.searchsorted(klid_u[lo:hi], lid))
        k2 = np.delete(key_u, j)
        l2 = np.delete(klid_u, j)
        nkey = base + u1
        p = int(np.searchsorted(k2, nkey, "right"))
        key_u = np.insert(k2, p, nkey)
        klid_u = np.insert(l2, p, lid)
        t_b.append((time.perf_counter() - t0) * 1e6)

        ok = ok and (int(key_u[p]) == nkey and int(klid_u[p]) == lid
                     and key_u.size == n_l and klid_u.size == n_l)
        ok = ok and not np.any((key_u == okey) & (klid_u == lid))
    store.key_u, store.klid_u = key_u, klid_u
    # what one code's (code, unit) index costs to build: a stable argsort of
    # the scope's keys (the same step certis.Store runs over the whole store)
    scope_rows = store.cline[store.cptr[code]:store.cptr[code + 1]]
    tb = []
    for _ in range(5):
        t0 = time.perf_counter()
        key = base + store.unit[scope_rows].astype(np.int64)
        o = np.argsort(key, kind="stable")
        tb.append((time.perf_counter() - t0) * 1e6)
        del key, o
    return dict(n_edits=len(sample), r_us=float(np.median(t_r)),
                b_us=float(np.median(t_b)), check_ok=bool(ok),
                build_us=float(np.median(tb)), build_n=int(len(scope_rows)),
                edits=[[int(x), int(store.unit[x])] for x in sample])


def cmd_run(a):
    plans = make_plans(a.scopes.split(",") if a.scopes else None,
                       a.shapes.split(",") if a.shapes else None,
                       a.dens.split(",") if a.dens else None)
    t_build = time.time()
    store, sigma0 = build_store(plans, seed=a.seed)
    build_s = time.time() - t_build
    sigma = sigma0.copy()
    ov8 = np.zeros(store.n_l, dtype=bool).view(np.uint8)
    n_max = max(p["n"] for p in plans)
    k_max = max(int(round(p["d"] * p["n"])) for p in plans) + 8
    buf = M.Buf(n_max, k_max)
    band, ref_us = quiet_band()
    print("store %d rows (%.1f MB of units), %d cells, index %.2fs %.1f MB, "
          "buf %.1f MB, build %.1fs, ref %.0f us"
          % (store.n_l, store.n_l * 2 / 1e6, len(plans), store.index_seconds,
             store.index_bytes / 1e6,
             sum(x.nbytes for x in (buf.b1, buf.b2, buf.i8, buf.ov, buf.o1,
                                    buf.o2, buf.i16)) / 1e6,
             build_s, ref_us * 1e6), flush=True)

    cells = []
    for ci, p in enumerate(plans):
        rng = np.random.default_rng(a.order_seed * 100003 + ci * 131 + 7)
        code = ci
        chk, cand = check_cell(store, sigma0, sigma, ov8, buf, code)
        if not chk["ok"]:
            raise SystemExit("correctness check failed at %s: %r" % (p["tag"], chk))
        k = int(len(cand))
        flips = [chk["arms"]["R"]["flips"]]
        sb = sigma0[cand]
        flip_pos = cand[sb == S_STAR].astype(np.int32)
        sig_band = sb.copy()

        def reset(cand=cand, sig_band=sig_band, flip_pos=flip_pos):
            if cand.size:
                sigma[cand] = sig_band
            if flip_pos.size:
                ov8[flip_pos] = 0

        ref0 = M.environment()
        how_R = M.build_rule(int(store.scope_len(code)))
        how_B = M.build_rule(k)
        jobs = {
            "R": (lambda c=code, h=how_R: arm_R(store, sigma, c, ov8, buf, DELTA_SIG, h), reset),
            "B": (lambda c=code, h=how_B: arm_B(store, sigma, c, ov8, buf, DELTA_SIG, h), reset),
            "PF": (lambda c=code: routed(store, sigma, c, ov8, buf, DELTA_SIG, False, how_R, how_B), reset),
            "VF": (lambda c=code: routed(store, sigma, c, ov8, buf, DELTA_SIG, True, how_R, how_B), reset),
        }
        tot = run_block(jobs, a.reps, rng)
        ref1 = M.environment()

        def st_maint(cand=cand, sig_band=sig_band):
            maintain(sigma, cand, sig_band, DELTA_SIG)

        sjobs = {
            "Q": (lambda c=code: store.band_u(c, CN, CO), lambda: None),
            "R_ve": (lambda c=code, h=how_R: verify_emit_R(store, sigma, c, ov8, buf, h), reset),
            "B_ve": (lambda cd=cand, h=how_B: verify_emit_B(store, sigma, cd, ov8, buf, h), reset),
            "MAINT": (st_maint, reset),
        }
        stg = run_block(sjobs, a.stage_reps, rng)

        n = store.scope_len(code)
        crit_band = bool(k + DP < KAPPA * n)
        veto = bool(KAPPA * n <= DP + QROWS)
        cell = dict(tag=p["tag"], scope=p["scope"], shape=p["shape"],
                    dens=p["dens"], d=p["d"], n=int(n), k=k,
                    dens_obs=k / max(n, 1), flips=flips[0],
                    crit_band=crit_band, veto=veto, check=chk,
                    t={kk: [float(x) for x in v] for kk, v in tot.items()},
                    stage={kk: [float(x) for x in v] for kk, v in stg.items()},
                    drift=float(ref1 / ref0), ref_us=float(ref0 * 1e6),
                    # A cell whose reference probe moves more than 10% inside
                    # its own window was sharing the machine.  The tight null
                    # band of the probe (env.quiet_band, about +-1.5%) is
                    # printed beside it but is too narrow to judge a cell by:
                    # a clean run drifts by a few percent and a busy one by
                    # 13% or more.
                    contaminated=bool(not (0.90 <= ref1 / ref0 <= 1.10)))
        cells.append(cell)
        rR, rB = float(np.median(tot["R"])), float(np.median(tot["B"]))
        rPF, rVF = float(np.median(tot["PF"])), float(np.median(tot["VF"]))
        sQ, sRv, sBv, sM = (float(np.median(stg[x])) for x in STAGES)
        print("%-22s n %6d k %6d fl %6d | R %8.1f B %8.1f PF %8.1f VF %8.1f "
              "| B/R %6.3f | Q %5.1f Rve %7.1f Bve %7.1f mt %6.1f | %s%s"
              % (p["tag"], n, k, flips[0], rR, rB, rPF, rVF, rB / rR, sQ, sRv,
                 sBv, sM, "band" if crit_band else "scan",
                 " *" if cell["contaminated"] else ""), flush=True)

    # ---- Phase D: one value edit, both layouts
    rk = None
    big_i = max(range(len(cells)), key=lambda i: cells[i]["k"]) if cells else None
    if big_i is not None and cells[big_i]["k"] > 0 and a.rekey:
        rk = rekey_bench(store, big_i)
        rk["cell"] = cells[big_i]["tag"]
        print("rekey: R side %.2f us, B side %.1f us per value edit (ok %s)"
              % (rk["r_us"], rk["b_us"], rk["check_ok"]), flush=True)

    res = dict(
        order_seed=int(a.order_seed), seed=int(a.seed), reps=int(a.reps),
        stage_reps=int(a.stage_reps), plans=plans,
        store=dict(n_l=int(store.n_l), index_seconds=float(store.index_seconds),
                   index_bytes=int(store.index_bytes), build_seconds=float(build_s),
                   index_bytes_per_row=store.index_bytes / store.n_l),
        tuple=dict(kappa=KAPPA, dp=DP, q_rows=QROWS, n_pre=N0_PRE,
                   cap=(CO, CN), aux=AUX, s_star=S_STAR, delta_sig=DELTA_SIG,
                   record=C.RECORD),
        env=dict(ref_us=ref_us * 1e6, quiet_band=list(band)),
        cells=cells, rekey=rk)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1)
    print("wrote %s" % a.out)
    return 0


# --------------------------------------------------------------- aggregation
def boot_ci(arr, q=(2.5, 97.5), B=4000, seed=7):
    arr = np.asarray(arr, float)
    rng = np.random.default_rng(seed)
    n = len(arr)
    idx = rng.integers(0, n, size=(B, n))
    m = np.median(arr[idx], axis=1)
    return float(np.percentile(m, q[0])), float(np.percentile(m, q[1]))


def med_range(v):
    v = [float(x) for x in v]
    return dict(med=float(np.median(v)), lo=min(v), hi=max(v), all=v)


def agg_cell(cs):
    c0 = cs[0]
    out = {k: c0[k] for k in ("tag", "scope", "shape", "dens", "d", "n", "k",
                              "dens_obs", "flips", "crit_band", "veto")}
    T = {a: [np.asarray(c["t"][a], float) for c in cs] for a in ARMS}
    S = {s: [np.asarray(c["stage"][s], float) for c in cs] for s in STAGES}

    arms = {}
    for a in ARMS:
        p50 = [float(np.median(t)) for t in T[a]]
        p95 = [float(np.percentile(t, 95)) for t in T[a]]
        p99 = [float(np.percentile(t, 99)) for t in T[a]]
        mean = [float(t.mean()) for t in T[a]]
        tot = [float(t.sum()) for t in T[a]]
        arms[a] = dict(p50=med_range(p50), p95=med_range(p95),
                       p99=med_range(p99), mean=med_range(mean),
                       total=med_range(tot))
    stages = {}
    for s in STAGES:
        stages[s] = dict(p50=med_range([float(np.median(t)) for t in S[s]]),
                         mean=med_range([float(t.mean()) for t in S[s]]))

    # paired B vs R, repetition r of one process shares the machine with
    # repetition r of the other arm
    diffs, ratios = [], []
    for tR, tB in zip(T["R"], T["B"]):
        diffs.append(tB - tR)
        ratios.append(tB / np.maximum(tR, 1e-12))
    pd_, pr = np.concatenate(diffs), np.concatenate(ratios)
    dci = boot_ci(pd_)
    rci = boot_ci(pr)
    paired = dict(
        n=int(len(pd_)), diff_med=float(np.median(pd_)), diff_ci=list(dci),
        ratio_med=float(np.median(pr)), ratio_ci=list(rci),
        frac_B_cheaper=float(np.mean(pd_ < 0)),
        per_process=[dict(diff_med=float(np.median(d)), ratio_med=float(np.median(r)),
                          p50R=float(np.median(a)), p50B=float(np.median(b)))
                     for d, r, a, b in zip(diffs, ratios, T["R"], T["B"])])

    # offline oracle: min of the two arms measured in the same repetition
    o_mean, o_total, picksB, regret = [], [], [], {a: [] for a in ARMS}
    for c in cs:
        tR, tB = np.asarray(c["t"]["R"], float), np.asarray(c["t"]["B"], float)
        o = np.minimum(tR, tB)
        o_mean.append(float(o.mean()))
        o_total.append(float(o.sum()))
        picksB.append(float(np.mean(tB < tR)))
        for a in ARMS:
            regret[a].append(float(np.mean(c["t"][a]) / np.mean(o) - 1))
    oracle = dict(mean=med_range(o_mean), total=med_range(o_total),
                  picks_B=med_range(picksB),
                  regret=dict((a, med_range(regret[a])) for a in ARMS))

    # closure: T_R vs R_ve + MAINT, T_B vs Q + B_ve + MAINT (per process)
    closR = [float(np.median(c["t"]["R"])) / max(float(np.median(c["stage"]["R_ve"])) +
               float(np.median(c["stage"]["MAINT"])), 1e-9) for c in cs]
    closB = [float(np.median(c["t"]["B"])) / max(float(np.median(c["stage"]["Q"])) +
               float(np.median(c["stage"]["B_ve"])) +
               float(np.median(c["stage"]["MAINT"])), 1e-9) for c in cs]
    out.update(arms=arms, stages=stages, paired_BR=paired, oracle=oracle,
               closure=dict(R=med_range(closR), B=med_range(closB)),
               drift=med_range([c["drift"] for c in cs]),
               contaminated=bool(any(c["contaminated"] for c in cs)))
    return out


def cmd_agg(a):
    res = [json.load(io.open(f, encoding="utf-8")) for f in a.files]
    n = len(res[0]["cells"])
    for r in res:
        assert len(r["cells"]) == n
        assert [c["tag"] for c in r["cells"]] == [c["tag"] for c in res[0]["cells"]]
    cells = [agg_cell([r["cells"][i] for r in res]) for i in range(n)]
    rk = [r["rekey"] for r in res if r.get("rekey")]
    rkeys = None
    if rk:
        rkeys = dict(r_us=med_range([x["r_us"] for x in rk]),
                     b_us=med_range([x["b_us"] for x in rk]),
                     build_us=med_range([x["build_us"] for x in rk]),
                     build_n=int(rk[0]["build_n"]),
                     check_ok=all(x["check_ok"] for x in rk))
    # phi*: share of value edits per correction at which a saving is eaten
    # m_star: corrections on one code at which the per-code index build repays
    for c in cells:
        sav = c["arms"]["R"]["mean"]["med"] - c["arms"]["B"]["mean"]["med"]
        c["saving_us"] = sav
        if rkeys:
            c["phi_star"] = sav / rkeys["b_us"]["med"] if rkeys["b_us"]["med"] > 0 else None
            c["phi_star_pct"] = 100.0 * c["phi_star"] if c["phi_star"] is not None else None
            c["m_star"] = (rkeys["build_us"]["med"] / sav) if sav > 0 else None
        else:
            c["phi_star"] = c["phi_star_pct"] = c["m_star"] = None
    out = dict(processes=[dict(order_seed=r["order_seed"], reps=r["reps"],
                               stage_reps=r["stage_reps"], env=r["env"],
                               store=r["store"], tuple=r["tuple"]) for r in res],
               n_proc=len(res), cells=cells, rekey=rkeys)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)

    # ---- print
    print("processes %d, %d cells, tuple %s" % (len(res), len(cells),
          json.dumps(res[0]["tuple"])))
    print("%-22s %6s %6s %5s | %8s %8s %8s %8s | %6s %-15s | %7s %7s %7s"
          % ("cell", "n", "k", "fl", "R p50", "B p50", "PF p50", "VF p50",
             "B/R", "B/R 95% CI", "R/orc", "PF/orc", "phi*%"))
    for c in cells:
        A = c["arms"]
        print("%-22s %6d %6d %5d | %8.1f %8.1f %8.1f %8.1f | %6.3f %6.3f-%-6.3f | %+6.1f%% %+6.1f%% %6.2f"
              % (c["tag"], c["n"], c["k"], c["flips"], A["R"]["p50"]["med"],
                 A["B"]["p50"]["med"], A["PF"]["p50"]["med"], A["VF"]["p50"]["med"],
                 c["paired_BR"]["ratio_med"], c["paired_BR"]["ratio_ci"][0],
                 c["paired_BR"]["ratio_ci"][1],
                 100 * c["oracle"]["regret"]["R"]["med"],
                 100 * c["oracle"]["regret"]["PF"]["med"],
                 c["phi_star_pct"] if c["phi_star_pct"] is not None else float("nan")))
    print("\ncomponents (p50 us, medians across processes)")
    print("%-22s %8s %8s %8s %8s %8s %8s | %6s %6s | %6s"
          % ("cell", "R", "B", "Q", "R_ve", "B_ve", "MAINT", "Rclos", "Bclos",
             "drift"))
    for c in cells:
        A, S = c["arms"], c["stages"]
        print("%-22s %8.1f %8.1f %8.1f %8.1f %8.1f %8.1f | %6.2f %6.2f | %6.2f"
              % (c["tag"], A["R"]["p50"]["med"], A["B"]["p50"]["med"],
                 S["Q"]["p50"]["med"], S["R_ve"]["p50"]["med"],
                 S["B_ve"]["p50"]["med"], S["MAINT"]["p50"]["med"],
                 c["closure"]["R"]["med"], c["closure"]["B"]["med"],
                 c["drift"]["med"]))
    if rkeys:
        print("\nrekey per value edit: R side %.2f us, B side %.1f us  (medians across processes; ok=%s)"
              % (rkeys["r_us"]["med"], rkeys["b_us"]["med"], rkeys["check_ok"]))
        print("index build for one code of %d rows: %.1f us" % (rkeys["build_n"], rkeys["build_us"]["med"]))
        print("break-even corrections per code (build / saving) and value-edit share:")
        for c in cells:
            if c["m_star"] is not None:
                print("  %-22s saving %8.1f us  m* %8.1f corrections  phi* %6.2f%%"
                      % (c["tag"], c["saving_us"], c["m_star"], c["phi_star_pct"]))
    print("wrote %s" % a.out)
    return 0


def cmd_all(a):
    files = []
    py = sys.executable
    # --out names the aggregate file; the per-process records sit beside it.
    # A smoke run (`--out exp/out/_repro_e2e.json`) therefore writes
    # _repro_e2e_p*.json and cannot overwrite the curated records the paper
    # reads (exp/out/e2e_breakeven.json, e2e_breakeven_p*.json), the way
    # reproduce.py's masked_pipeline step must pass --out for the same reason.
    out = a.out or os.path.join(OUT, "e2e_breakeven.json")
    prefix = out[:-5] if out.endswith(".json") else out
    for k in range(a.processes):
        f = prefix + "_p%d.json" % (k + 1)
        cmd = [py, os.path.abspath(__file__), "run", "--out", f,
               "--reps", str(a.reps), "--stage-reps", str(a.stage_reps),
               "--order-seed", str(k + 1), "--seed", str(a.seed)]
        if a.scopes:
            cmd += ["--scopes", a.scopes]
        if a.shapes:
            cmd += ["--shapes", a.shapes]
        if a.dens:
            cmd += ["--dens", a.dens]
        print("\n### process %d/%d: %s" % (k + 1, a.processes, " ".join(cmd)),
              flush=True)
        rc = subprocess.call(cmd)
        if rc != 0:
            raise SystemExit("child failed rc=%d" % rc)
        files.append(f)
    a.files = files
    a.out = out
    return cmd_agg(a)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run")
    r.add_argument("--reps", type=int, default=60)
    r.add_argument("--stage-reps", type=int, default=40)
    r.add_argument("--order-seed", type=int, default=1)
    r.add_argument("--seed", type=int, default=M.SEED)
    r.add_argument("--scopes", default=None)
    r.add_argument("--shapes", default=None)
    r.add_argument("--dens", default=None)
    r.add_argument("--rekey", type=int, default=1)
    r.add_argument("--out", default=os.path.join(OUT, "e2e_breakeven_p1.json"))
    r.set_defaults(func=cmd_run)

    g = sub.add_parser("agg")
    g.add_argument("files", nargs="+")
    g.add_argument("--out", default=os.path.join(OUT, "e2e_breakeven.json"))
    g.set_defaults(func=cmd_agg)

    al = sub.add_parser("all")
    al.add_argument("--processes", type=int, default=3)
    al.add_argument("--reps", type=int, default=60)
    al.add_argument("--stage-reps", type=int, default=40)
    al.add_argument("--seed", type=int, default=M.SEED)
    al.add_argument("--scopes", default=None)
    al.add_argument("--shapes", default=None)
    al.add_argument("--dens", default=None)
    al.add_argument("--out", default=None,
                    help="aggregate file; per-process records sit beside it "
                         "(default exp/out/e2e_breakeven.json)")
    al.set_defaults(func=cmd_all)

    a = ap.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())