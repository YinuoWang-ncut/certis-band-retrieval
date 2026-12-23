#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Closed-loop routing experiment (round-15 review, experiment 1).

One correction sequence, one maintainable index, four policies, three
value-edit tiers.  The object is the *whole trace*, not one cell:

  R    always recompute the affected scope (no sorted index; O(1) value edits)
  B    always take the band (probe inside the clock; value edits re-key the
       flat sorted (code, unit) array, np.delete + np.insert)
  PF   probe first, route by Eq. (9) (k + dp < kappa n), else scan; pays the
       probe on every correction and re-keys on every value edit
  VF   veto first with Eq. (10) on n alone, else as PF

Trace: 12 codes (4 published scopes x {flip, mixed, masked}); 12 rounds, each
round one cap correction per code, alternating tighten (4 -> 2) and loosen
(2 -> 4), so the support state must survive tighten, loosen and the value
edits that fall between them.  Every arm carries its own support array and
its own copy of the store arrays.  After every batch, on repetition 0, the
emitted net delta is compared with an oracle that recomputes the disjunction
from scratch for the whole code; mid-trace and at the end the whole support
array is compared with the oracle formula.  Any mismatch aborts.

Value-edit tiers: 0, 2 and 16 edits per 144-correction trace (0%, 1.4%,
11.1% of corrections).  An edit toggles one line between units 4 and 5,
which changes the line's support count but never its verdict on either cap
(4 and 5 are both condemned while AUX condemns), so edits stress index and
state maintenance, not emission.

Also timed, outside the trace: per-stage medians (Q probe, R_ve, B_ve,
MAINT write-back), one value-edit re-key on the flat sorted array, one
code's sorted index build, and the store build.

  python closed_loop.py run --out out/closed_loop_p1.json --seed-order 1
  python closed_loop.py agg out/closed_loop_p1.json ... --out out/closed_loop.json
  python closed_loop.py all --processes 3 --out out/closed_loop.json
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

BIG = C.BIG
AUX = M.AUX_CAP                                           # 3
CAP_HI, CAP_LO = M.CAP_OLD, M.CAP_NEW                     # 4 -> 2 tighten
KAPPA = float(C.KAPPA)
DP = float(C.DP)
QROWS = float(C.QROWS)
SEED = M.SEED

SCOPES = [("s401", 401), ("q1", 6969), ("med", 44606), ("q3", 412875)]
SHAPES = [("flip", 0.042), ("mixed", 0.401), ("masked", 0.401)]
D_POOL = 0.01                     # per-code edit pool at unit 4 (added to flip)
ROUNDS = 12
TIERS = [("zero", 0), ("low", 2), ("high", 16)]   # edits per trace (144 corr.)
ARMS = ["R", "B", "PF", "VF"]
STAGES = ["Q", "R_ve", "B_ve", "MAINT"]


# ------------------------------------------------------------------- the store
def code_plans():
    out = []
    for sn, n in SCOPES:
        for sh, d in SHAPES:
            out.append(dict(scope=sn, shape=sh, n=n, d=d, tag="%s/%s" % (sn, sh)))
    return out


def build_closed_store(plans, seed=SEED):
    rng = np.random.default_rng(seed)
    n_c = [int(p["n"]) for p in plans]
    total = int(sum(n_c))
    code_of = np.repeat(np.arange(len(plans), dtype=np.int32), n_c)
    code_of = code_of[rng.permutation(total)]
    unit = np.ones(total, dtype=np.int16)
    for code, p in enumerate(plans):
        pos = np.flatnonzero(code_of == code)
        k = int(round(p["d"] * len(pos)))
        pick = rng.choice(pos, size=min(k, len(pos)), replace=False)
        if p["shape"] == "flip":
            unit[pick] = CAP_LO + 1                    # 3: flips on tighten
        elif p["shape"] == "masked":
            unit[pick] = CAP_HI                        # 4: masked on tighten
        else:
            half = k // 2
            unit[pick[:half]] = CAP_LO + 1
            unit[pick[half:]] = CAP_HI
        rest = np.setdiff1d(pos, pick, assume_unique=False)
        if len(rest):
            below = rest[rng.random(len(rest)) < 0.20]
            unit[below] = rng.integers(1, CAP_LO + 1, len(below)).astype(np.int16)
            over = rest[rng.random(len(rest)) < 0.12]
            unit[over] = rng.integers(CAP_HI + 1, 21, len(over)).astype(np.int16)
            if p["shape"] == "flip":
                pool = rest[rng.random(len(rest)) < D_POOL]
                unit[pool] = CAP_HI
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
    return store, override


def initial_state(store, caps):
    ov = store.override[store.gid]
    sig = ((store.unit > caps[store.code]).astype(np.int8)
           + (store.unit > AUX).astype(np.int8))
    sig = np.where(ov, np.int8(-1), sig).astype(np.int8)
    return sig


# ------------------------------------------------------------------ arm logic
def mask_state(sigma, src, cnt, buf, out, s_star):
    if not cnt:
        return 0, None
    sv = sigma[src[:cnt]]
    mk = buf.b1[:cnt]
    np.equal(sv, s_star, out=mk)
    keep = int(np.count_nonzero(mk))
    return M._compact(mk, src[:cnt], keep, out, "fast"), sv


def maintain(sigma, pos, sv, delta):
    if pos.size == 0:
        return
    m = sv >= 0
    sigma[pos[m]] = (sv[m] + np.int8(delta)).astype(np.int8)


def verify_emit_R(v, sigma, code, lo, hi, s_star, ov8, buf, how):
    lo_i, hi_i = v.cptr[code], v.cptr[code + 1]
    m = buf.b1[:hi_i - lo_i]
    u = v.unit_c[lo_i:hi_i]
    np.greater(u, lo, out=m)
    np.greater(u, hi, out=buf.b2[:hi_i - lo_i])
    np.not_equal(m, buf.b2[:hi_i - lo_i], out=m)
    kscan = int(np.count_nonzero(m))
    kscan = M._compact(m, v.cline[lo_i:hi_i], kscan, buf.o1, how)
    cnt, sv = mask_state(sigma, buf.o1, kscan, buf, buf.o2, s_star)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def verify_emit_B(v, sigma, cand, lo, hi, s_star, ov8, buf, how):
    k = len(cand)
    if not k:
        return 0, 0, 0, None
    vals = M._gather(v.unit, cand, buf.i16, "fast")
    m = buf.b1[:k]
    np.greater(vals, lo, out=m)
    np.greater(vals, hi, out=buf.b2[:k])
    np.not_equal(m, buf.b2[:k], out=m)
    kscan = int(np.count_nonzero(m))
    kscan = M._compact(m, cand, kscan, buf.o1, how)
    cnt, sv = mask_state(sigma, buf.o1, kscan, buf, buf.o2, s_star)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def core_R(v, sigma, code, lo, hi, s_star, ov8, buf, delta, how):
    fresh, kscan, cnt, sv = verify_emit_R(v, sigma, code, lo, hi, s_star, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


def core_B(v, sigma, cand, lo, hi, s_star, ov8, buf, delta, how):
    fresh, kscan, cnt, sv = verify_emit_B(v, sigma, cand, lo, hi, s_star, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


class View:
    def __init__(self, store, sigma0, caps, with_index):
        self.unit = store.unit.copy()
        self.unit_c = store.unit_c.copy()
        self.sigma = sigma0.copy()
        self.cap = list(caps)
        self.cptr = store.cptr
        self.cline = store.cline
        self.n_l = store.n_l
        self.with_index = with_index
        if with_index:
            self.key_u = store.key_u.copy()
            self.klid_u = store.klid_u.copy()
        self.row_of_lid = np.empty(self.n_l, dtype=np.int32)
        self.row_of_lid[store.cline] = np.arange(self.n_l, dtype=np.int32)

    def scope_len(self, code):
        return int(self.cptr[code + 1] - self.cptr[code])

    def band_u(self, code, lo, hi):
        base = int(code) * BIG
        a = np.searchsorted(self.key_u, base + int(lo), side="right")
        b = np.searchsorted(self.key_u, base + int(hi), side="right")
        return self.klid_u[a:b]


def rekey(view, code, lid, u0, u1):
    base = int(code) * BIG
    okey = base + int(u0)
    key = view.key_u
    klid = view.klid_u
    lo = int(np.searchsorted(key, okey, side="left"))
    hi = int(np.searchsorted(key, okey, side="right"))
    j = lo + int(np.searchsorted(klid[lo:hi], lid))
    k2 = np.delete(key, j)
    l2 = np.delete(klid, j)
    nkey = base + int(u1)
    p = int(np.searchsorted(k2, nkey, side="right"))
    view.key_u = np.insert(k2, p, nkey)
    view.klid_u = np.insert(l2, p, lid)


def apply_edit(view, lid, u1, cap):
    u0 = int(view.unit[lid])
    view.unit[lid] = u1
    view.unit_c[view.row_of_lid[lid]] = u1
    s = int(view.sigma[lid])
    if s >= 0:
        d = (int(u1 > cap) - int(u0 > cap)) + (int(u1 > AUX) - int(u0 > AUX))
        view.sigma[lid] = np.int8(s + d)


def run_arm(view, arm, code, cap_old, cap_new, ov8, buf, how_R, how_B):
    lo, hi = (cap_new, cap_old) if cap_new < cap_old else (cap_old, cap_new)
    delta = 1 if cap_new < cap_old else -1
    s_star = 0 if cap_new < cap_old else 1
    n = view.scope_len(code)
    if arm == "R":
        return core_R(view, view.sigma, code, lo, hi, s_star, ov8, buf, delta, how_R)
    if arm == "B":
        cand = view.band_u(code, lo, hi)
        return core_B(view, view.sigma, cand, lo, hi, s_star, ov8, buf, delta, how_B)
    if arm == "VF" and KAPPA * n <= DP + QROWS:
        return core_R(view, view.sigma, code, lo, hi, s_star, ov8, buf, delta, how_R)
    cand = view.band_u(code, lo, hi)
    k = int(len(cand))
    if k + DP < KAPPA * n:
        return core_B(view, view.sigma, cand, lo, hi, s_star, ov8, buf, delta, how_B)
    return core_R(view, view.sigma, code, lo, hi, s_star, ov8, buf, delta, how_R)


# ----------------------------------------------------------------- the trace
def build_trace(store, plans, rounds=ROUNDS):
    """Deterministic trace: rounds alternate tighten/loosen over all codes;
    edits (per tier) toggle lines of the step's code between units 4 and 5."""
    n_steps = rounds * len(plans)
    steps = []
    for r in range(rounds):
        tighten = (r % 2 == 0)
        for c in range(len(plans)):
            c_old = CAP_HI if tighten else CAP_LO
            steps.append(dict(round=r, code=c, cap_old=c_old,
                              cap_new=CAP_LO if tighten else CAP_HI,
                              tighten=tighten))
    # per-code edit pools: non-overridden lines currently at unit 4
    rng = np.random.default_rng(SEED + 17)
    pools = []
    for c in range(len(plans)):
        lid = store.cline[store.cptr[c]:store.cptr[c + 1]]
        ov = store.override[store.gid[lid]]
        pl = lid[(store.unit[lid] == CAP_HI) & (~ov)]
        pools.append(pl)
    tiers = {}
    for tname, n_edit in TIERS:
        edits = [[] for _ in range(n_steps)]
        cur = {}                       # lid -> current unit (4 or 5)
        if n_edit:
            # spread edits evenly over the trace, cycling codes
            slots = [int(round((j + 0.5) * n_steps / n_edit - 0.5)) for j in range(n_edit)]
            slots = [min(n_steps - 1, max(0, s)) for s in slots]
            used = {}
            for j, s in enumerate(slots):
                c = steps[s]["code"]
                pool = pools[c]
                if len(pool) == 0:
                    continue
                idx = used.get(c, 0)
                lid = int(pool[(idx * 7 + j * 13) % len(pool)])
                used[c] = idx + 1
                u0 = cur.get(lid, CAP_HI)
                u1 = 5 if u0 == CAP_HI else CAP_HI
                cur[lid] = u1
                edits[s].append([int(lid), int(u0), int(u1)])
        tiers[tname] = edits
    return steps, tiers


def oracle_step(store, units_o, caps_o, step, edits):
    """Independent full recomputation on the step's code.  Returns the delta
    set, the post-step oracle support values on the code, and asserts that no
    edit flips a verdict (edits only move units between 4 and 5)."""
    c = step["code"]
    lid = store.cline[store.cptr[c]:store.cptr[c + 1]]
    ov = store.override[store.gid[lid]]
    cap_old, cap_new = caps_o[c], step["cap_new"]

    def verd(u, cap):
        return ((u > cap) & ~ov) | (u > AUX)

    u_before = units_o[lid].copy()
    for (l, u0, u1) in edits:
        assert units_o[l] == u0
        units_o[l] = u1
    u_mid = units_o[lid]
    assert np.array_equal(verd(u_before, cap_old), verd(u_mid, cap_old)), "edit flipped verdict"
    dset = np.sort(lid[verd(u_mid, cap_old) != verd(u_mid, cap_new)].astype(np.int32))
    caps_o[c] = cap_new
    sig = ((u_mid > cap_new).astype(np.int8) + (u_mid > AUX).astype(np.int8))
    sig = np.where(ov, np.int8(-1), sig).astype(np.int8)
    return dset, lid, sig


def snapshot(view):
    snap = dict(unit=view.unit.copy(), unit_c=view.unit_c.copy(),
                sigma=view.sigma.copy(), cap=list(view.cap))
    if view.with_index:
        snap["key_u"] = view.key_u.copy()
        snap["klid_u"] = view.klid_u.copy()
    return snap


def restore(view, snap):
    view.unit[:] = snap["unit"]
    view.unit_c[:] = snap["unit_c"]
    view.sigma[:] = snap["sigma"]
    view.cap = list(snap["cap"])
    if view.with_index:
        view.key_u[:] = snap["key_u"]
        view.klid_u[:] = snap["klid_u"]


def cmd_run(a):
    plans = code_plans()
    t0 = time.time()
    store, override = build_closed_store(plans, seed=a.seed)
    build_s = time.time() - t0
    init_caps = [CAP_HI] * len(plans)
    sigma0 = initial_state(store, np.asarray(init_caps, dtype=np.int16)[store.code])
    n_max = max(p["n"] for p in plans)
    k_max = max(int(round((p["d"] + D_POOL) * p["n"])) for p in plans) + 16
    buf = M.Buf(n_max, k_max)
    print("store %d rows, %d codes, index %.2fs %.1f MB, build %.1fs"
          % (store.n_l, len(plans), store.index_seconds, store.index_bytes / 1e6, build_s),
          flush=True)

    steps, tiers = build_trace(store, plans)

    # ---- oracle deltas for every tier (independent simulation)
    oracle = {}
    for tname, _ in TIERS:
        units_o = store.unit.copy()
        caps_o = list(init_caps)
        dsets, checks = [], []
        for s, step in enumerate(steps):
            dset, lid, sig = oracle_step(store, units_o, caps_o, step, tiers[tname][s])
            dsets.append(dset)
            checks.append((lid, sig))
        full = ((units_o > np.asarray(caps_o, dtype=np.int16)[store.code]).astype(np.int8)
                + (units_o > AUX).astype(np.int8))
        full = np.where(override[store.gid], np.int8(-1), full).astype(np.int8)
        oracle[tname] = dict(dsets=dsets, checks=checks, full_sig=full)

    # ---- views: R has no index; B, PF, VF carry and re-key the sorted array
    views = {arm: View(store, sigma0, init_caps, with_index=(arm != "R")) for arm in ARMS}
    snaps = {arm: snapshot(views[arm]) for arm in ARMS}
    hows = {}
    for ci, p in enumerate(plans):
        hows[ci] = (M.build_rule(int(plans[ci]["n"])),
                    M.build_rule(int(round((p["d"] + D_POOL) * p["n"])) + 16))

    results = {}
    for ti, (tname, n_edit) in enumerate(TIERS):
        edits_t = tiers[tname]
        per_arm = {arm: dict(step_us=[], total_us=[]) for arm in ARMS}
        bad = 0
        for rep in range(a.reps):
            rng = np.random.default_rng(a.order_seed * 100003 + ti * 1009 + rep * 37 + 5)
            order = [str(x) for x in rng.permutation(ARMS)]
            for arm in order:
                v = views[arm]
                restore(v, snaps[arm])
                ov8 = np.zeros(v.n_l, dtype=bool).view(np.uint8)
                st = []
                tt0 = time.perf_counter()
                for s, step in enumerate(steps):
                    c = step["code"]
                    cap_old = v.cap[c]
                    how_R, how_B = hows[c]
                    t1 = time.perf_counter()
                    for (lid, u0, u1) in edits_t[s]:
                        apply_edit(v, lid, u1, cap_old)
                        if v.with_index:
                            rekey(v, c, lid, u0, u1)
                    fresh, ks, cn = run_arm(v, arm, c, cap_old, step["cap_new"],
                                            ov8, buf, how_R, how_B)
                    # emit is inside run_arm; state update of cap outside clock
                    st.append((time.perf_counter() - t1) * 1e6)
                    v.cap[c] = step["cap_new"]
                    ov8[:] = 0
                    if rep == 0:
                        got = np.sort(buf.o2[:cn].astype(np.int32).copy())
                        exp = oracle[tname]["dsets"][s]
                        if not (np.array_equal(got, exp) and fresh == len(exp)):
                            bad += 1
                            if bad <= 5:
                                print("MISMATCH", tname, arm, s, p_tag(plans, c),
                                      "got", len(got), "exp", len(exp), "fresh", fresh,
                                      flush=True)
                total = (time.perf_counter() - tt0) * 1e6
                per_arm[arm]["step_us"].extend([float(x) for x in st])
                per_arm[arm]["total_us"].append(float(total))
                if rep == 0:
                    lid, sig = oracle[tname]["checks"][-1]
                    if not np.array_equal(v.sigma[lid], sig):
                        bad += 1
                        print("STATE MISMATCH", tname, arm, flush=True)
                    if not np.array_equal(v.sigma, oracle[tname]["full_sig"]):
                        bad += 1
                        print("FULL STATE MISMATCH", tname, arm, flush=True)
        if bad:
            raise SystemExit("correctness failures: %d" % bad)
        results[tname] = per_arm
        print("tier %-5s edits %2d: " % (tname, n_edit) + " ".join(
            "%s p50 %.1f tot %.1f" % (arm,
                float(np.median(per_arm[arm]["step_us"])),
                float(np.median(per_arm[arm]["total_us"]))) for arm in ARMS), flush=True)

    # ---- stages (outside the trace, initial state, tighten direction)
    vR = views["R"]; vB = views["B"]
    restore(vR, snaps["R"]); restore(vB, snaps["B"])
    ov8 = np.zeros(store.n_l, dtype=bool).view(np.uint8)
    stage_reps = a.stage_reps
    stages = {}
    for ci, p in enumerate(plans):
        how_R, how_B = hows[ci]
        n = int(p["n"])
        k_c = int(round((p["d"] + (D_POOL if p["shape"] == "flip" else 0.0)) * n))
        cand = vB.band_u(ci, CAP_LO, CAP_HI)

        def jobs_for(ci=ci, how_R=how_R, how_B=how_B, cand=cand):
            jobs = {}

            def resetB():
                vB.sigma[:] = snaps["B"]["sigma"]
                ov8[:] = 0

            def resetR():
                vR.sigma[:] = snaps["R"]["sigma"]
                ov8[:] = 0

            jobs["Q"] = (lambda: vB.band_u(ci, CAP_LO, CAP_HI), lambda: None)
            jobs["R_ve"] = (lambda: verify_emit_R(vR, vR.sigma, ci, CAP_LO, CAP_HI, 0, ov8, buf, how_R), resetR)
            jobs["B_ve"] = (lambda: verify_emit_B(vB, vB.sigma, cand, CAP_LO, CAP_HI, 0, ov8, buf, how_B), resetB)
            sv0 = vB.sigma[cand].copy() if len(cand) else np.zeros(0, np.int8)

            def maint():
                maintain(vB.sigma, cand, sv0, 1)
            jobs["MAINT"] = (maint, resetB)
            return jobs

        jobs = jobs_for()
        rng = np.random.default_rng(a.order_seed * 7919 + ci * 53 + 11)
        for _, (call, reset) in jobs.items():
            reset(); call(); reset()
        out = {s: np.empty(stage_reps) for s in STAGES}
        for r in range(stage_reps):
            order = [str(x) for x in rng.permutation(STAGES)]
            for s in order:
                call, reset = jobs[s]
                reset()
                t1 = time.perf_counter()
                call()
                out[s][r] = (time.perf_counter() - t1) * 1e6
        stages[p["tag"]] = {s: float(np.median(out[s])) for s in STAGES}
        restore(vR, snaps["R"]); restore(vB, snaps["B"])
    # per-code sorted index build
    build_us = {}
    for ci, p in enumerate(plans):
        rows = store.cline[store.cptr[ci]:store.cptr[ci + 1]]
        base = ci * BIG
        ts = []
        for _ in range(5):
            t1 = time.perf_counter()
            key = base + store.unit[rows].astype(np.int64)
            o = np.argsort(key, kind="stable")
            ts.append((time.perf_counter() - t1) * 1e6)
            del key, o
        build_us[p["tag"]] = float(np.median(ts))

    # ---- one value edit: R side (two scalar writes) and B side (re-key)
    # pick the largest scope's mixed code
    ci = max(range(len(plans)), key=lambda i: (plans[i]["n"] if plans[i]["shape"] == "mixed" else -1))
    v = views["B"]; restore(v, snaps["B"])
    rr = np.random.default_rng(a.order_seed * 97 + 3)
    counts = {p["tag"]: 0 for p in plans}
    for st in steps:
        counts[plans[st["code"]]["tag"]] += 1
    lid = int(v.band_u(ci, CAP_LO, CAP_HI)[0]) if len(v.band_u(ci, CAP_LO, CAP_HI)) else int(store.cline[store.cptr[ci]])
    t_r, t_b = [], []
    ok = True
    for it in range(9):
        u0 = int(v.unit[lid]); u1 = 5 if u0 == 4 else 4
        how_r = v.row_of_lid[lid]
        t1 = time.perf_counter()
        v.unit[lid] = u1
        v.unit_c[how_r] = u1
        t_r.append((time.perf_counter() - t1) * 1e6)
        t1 = time.perf_counter()
        rekey(v, ci, lid, u0, u1)
        t_b.append((time.perf_counter() - t1) * 1e6)
        ok = ok and int(v.unit[lid]) == u1
        # next edit on another line of the same pool
        pool = v.band_u(ci, CAP_LO, CAP_HI)
        lid = int(pool[(it * 31 + 7) % len(pool)]) if len(pool) else lid
    rekey_res = dict(r_us=float(np.median(t_r)), b_us=float(np.median(t_b)),
                     n_edits=9, check_ok=bool(ok), code=plans[ci]["tag"])

    res = dict(
        seed=int(a.seed), order_seed=int(a.order_seed), reps=int(a.reps),
        rounds=ROUNDS, n_steps=len(steps), n_edit_costs=len(steps) * 0,
        plans=plans, tiers=[dict(name=n, edits=e, phi=e / len(steps)) for n, e in TIERS],
        tuple=dict(kappa=KAPPA, dp=DP, q_rows=QROWS, cap_hi=CAP_HI, cap_lo=CAP_LO,
                   aux=AUX, record=getattr(C, "RECORD", "")),
        store=dict(n_l=int(store.n_l), index_seconds=float(store.index_seconds),
                   index_bytes=int(store.index_bytes),
                   unit_key_bytes=int(store.key_u.nbytes + store.klid_u.nbytes),
                   build_seconds=float(build_s)),
        steps_n=len(steps),
        results=results, stages=stages, build_us=build_us, rekey=rekey_res)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh)
    print("wrote", a.out, "rekey R %.1f us / B %.1f us, build q3-mixed %.1f us"
          % (rekey_res["r_us"], rekey_res["b_us"], build_us[plans[ci]["tag"]]), flush=True)
    return 0


def p_tag(plans, c):
    return plans[c]["tag"]


def cmd_agg(a):
    res = [json.load(io.open(f, encoding="utf-8")) for f in a.files]
    r0 = res[0]
    plans = r0["plans"]
    out = dict(n_proc=len(res), rounds=r0["rounds"], n_steps=r0["n_steps"],
               tuple=r0["tuple"], tiers=r0["tiers"], plans=plans,
               store=r0["store"], rekey=r0["rekey"], tiers_out={})
    for tdict in r0["tiers"]:
        tname = tdict["name"]
        arms = {}
        for arm in ARMS:
            p50 = [float(np.median(r["results"][tname][arm]["step_us"])) for r in res]
            p99 = [float(np.percentile(r["results"][tname][arm]["step_us"], 99)) for r in res]
            tot = [float(np.median(r["results"][tname][arm]["total_us"])) for r in res]
            arms[arm] = dict(p50=float(np.median(p50)), p50_all=p50,
                             p99=float(np.median(p99)), p99_all=p99,
                             total=float(np.median(tot)), total_all=tot)
        out["tiers_out"][tname] = dict(edits=tdict["edits"], phi=tdict["phi"], arms=arms)
    stages = {}
    for tag in r0["stages"]:
        stages[tag] = {s: float(np.median([r["stages"][tag][s] for r in res])) for s in STAGES}
    out["stages"] = stages
    out["build_us"] = {k: float(np.median([r["build_us"][k] for r in res])) for k in r0["build_us"]}
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("closed loop: %d processes, %d steps/trace, store %d rows, index %.1f MB (%.1f B/row)"
          % (len(res), r0["n_steps"], r0["store"]["n_l"], r0["store"]["index_bytes"] / 1e6,
             r0["store"]["index_bytes"] / r0["store"]["n_l"]))
    print("%-6s %5s | %-28s | %-28s" % ("tier", "edits", "p50 us (R/B/PF/VF)", "trace ms (R/B/PF/VF)"))
    for tdict in r0["tiers"]:
        tname = tdict["name"]
        t = out["tiers_out"][tname]["arms"]
        print("%-6s %5d | %7.1f %7.1f %7.1f %7.1f | %6.2f %6.2f %6.2f %6.2f"
              % (tname, tdict["edits"], t["R"]["p50"], t["B"]["p50"], t["PF"]["p50"], t["VF"]["p50"],
                 t["R"]["total"] / 1e3, t["B"]["total"] / 1e3, t["PF"]["total"] / 1e3, t["VF"]["total"] / 1e3))
    print("%-6s %5s | %-28s" % ("", "", "p99 us (R/B/PF/VF)"))
    for tdict in r0["tiers"]:
        t = out["tiers_out"][tdict["name"]]["arms"]
        print("%-6s %5d | %7.1f %7.1f %7.1f %7.1f" % (tdict["name"], tdict["edits"],
              t["R"]["p99"], t["B"]["p99"], t["PF"]["p99"], t["VF"]["p99"]))
    print("rekey: R %.1f us, B %.1f us; store index %.2f s; per-code build q3-mixed %.1f us"
          % (r0["rekey"]["r_us"], r0["rekey"]["b_us"], r0["store"]["index_seconds"],
             out["build_us"]["q3/mixed"]))
    print("stages (us): " + " | ".join("%s Q %.1f R_ve %.1f B_ve %.1f MT %.1f" % (
        tag, stages[tag]["Q"], stages[tag]["R_ve"], stages[tag]["B_ve"], stages[tag]["MAINT"])
        for tag in ("s401/flip", "med/mixed", "q3/mixed", "q3/masked")))
    print("wrote", a.out)
    return 0


def cmd_all(a):
    files = []
    py = sys.executable
    out = a.out or os.path.join(OUT, "closed_loop.json")
    prefix = out[:-5] if out.endswith(".json") else out
    for k in range(a.processes):
        f = prefix + "_p%d.json" % (k + 1)
        cmd = [py, os.path.abspath(__file__), "run", "--out", f,
               "--reps", str(a.reps), "--stage-reps", str(a.stage_reps),
               "--order-seed", str(k + 1), "--seed", str(a.seed)]
        print("\n### process %d/%d: %s" % (k + 1, a.processes, " ".join(cmd)), flush=True)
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
    r.add_argument("--reps", type=int, default=12)
    r.add_argument("--stage-reps", type=int, default=9)
    r.add_argument("--order-seed", type=int, default=1)
    r.add_argument("--seed", type=int, default=SEED)
    r.add_argument("--out", default=os.path.join(OUT, "closed_loop_p1.json"))
    r.set_defaults(func=cmd_run)
    g = sub.add_parser("agg")
    g.add_argument("files", nargs="+")
    g.add_argument("--out", default=os.path.join(OUT, "closed_loop.json"))
    g.set_defaults(func=cmd_agg)
    al = sub.add_parser("all")
    al.add_argument("--processes", type=int, default=3)
    al.add_argument("--reps", type=int, default=12)
    al.add_argument("--stage-reps", type=int, default=9)
    al.add_argument("--seed", type=int, default=SEED)
    al.add_argument("--out", default=None)
    al.set_defaults(func=cmd_all)
    a = ap.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())