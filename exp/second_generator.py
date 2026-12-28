#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Second generator: relative-threshold claims on a continuous score axis.

This is the generality check for the controlled replay in
`e2e_breakeven.py`.  It shares no rule family, schema, judged quantity or
density band with the cap/unit generator:

  schema    claim line = (tier, normalized score, override, entity/day group)
            score = amount / tier mean, stored as float32 in [0, 1]
  rule      relative threshold: violated iff score > lambda
            moved rule lambda: 0.80 -> 0.40 (tightening)
            standing rule lambda_aux = 0.60
  band      candidate iff 0.40 < score <= 0.80
  shapes    masked: candidates in (0.60, 0.80] (standing rule condemns)
            flip:   candidates in (0.40, 0.60] (no standing support)
            mixed:  half in each region
            empty:  no score in (0.40, 0.80]
  densities 0.06 and 0.30 (different from the cap generator's 0.042/0.401)

The four scope sizes and the two physical layouts are the same as Table 9,
so the output can be read cell-for-cell beside that table.  Timed work is the
whole obligation: probe, verify, mask, emit, and support write-back.

  python second_generator.py run --reps 60 --stage-reps 40 --order-seed 1 \
         --out out/second_generator_p1.json
  python second_generator.py agg --out out/second_generator.json \
         out/second_generator_p1.json out/second_generator_p2.json ...
"""
import argparse
import io
import json
import os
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

NEW, OLD, AUX = 0.40, 0.80, 0.60
S_STAR = 1 if NEW > OLD else 0
DELTA_SIG = 1 if S_STAR == 0 else -1
DAYS_PER_GROUP = 58
OVERRIDE_P = 0.18
SEED = 424242

SCOPES = [("s401", 401), ("q1", 6969), ("med", 44606), ("q3", 412875)]
DENS = [("sparse", 0.06), ("dense", 0.30)]
SHAPES = ["empty", "masked", "flip", "mixed"]
ARMS = ["R", "B"]
STAGES = ["Q", "R_ve", "B_ve", "MAINT"]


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


class RelStore:
    """Two layouts over one relative-score store: code-clustered score copy and
    one sorted (code, score) key.  No unit/cap index is built."""

    def __init__(self, score, code, cline, cptr, gid, override, build_index=True):
        self.score = score
        self.code = code
        self.cline = cline
        self.cptr = cptr
        self.gid = gid
        self.n_l = int(len(score))
        self.n_g = int(gid.max()) + 1 if len(gid) else 0
        self.override = override
        self.score_c = self.score[self.cline]
        self.index_seconds = 0.0
        self.index_bytes = 0
        if build_index:
            t0 = time.perf_counter()
            key = self.code.astype(np.float64) * 10.0 + self.score.astype(np.float64)
            o = np.argsort(key, kind="stable")
            self.key_sorted = key[o]
            self.klid = o.astype(np.int32)
            self.index_bytes = self.key_sorted.nbytes + self.klid.nbytes
            self.index_seconds = time.perf_counter() - t0

    def scope_len(self, code):
        return int(self.cptr[code + 1] - self.cptr[code])

    def band(self, code, lo, hi):
        """Lines on code with lo < score <= hi."""
        base = float(code) * 10.0
        a = np.searchsorted(self.key_sorted, base + lo, side="right")
        b = np.searchsorted(self.key_sorted, base + hi, side="right")
        return self.klid[a:b]


class Buf2:
    def __init__(self, n_max, k_max):
        self.b1 = np.zeros(n_max, dtype=bool)
        self.b2 = np.zeros(n_max, dtype=bool)
        self.i8 = np.zeros(n_max, dtype=np.int8)
        self.ov = np.zeros(n_max, dtype=np.uint8)
        self.f32 = np.zeros(k_max, dtype=np.float32)
        self.o1 = np.zeros(k_max, dtype=np.int32)
        self.o2 = np.zeros(k_max, dtype=np.int32)


def build_store(plans, seed=SEED):
    rng = np.random.default_rng(seed)
    n_c = [int(p["n"]) for p in plans]
    total = int(sum(n_c))
    code_of = np.repeat(np.arange(len(plans), dtype=np.int32), n_c)
    code_of = code_of[rng.permutation(total)]
    score = np.empty(total, dtype=np.float32)
    for code, p in enumerate(plans):
        pos = np.flatnonzero(code_of == code)
        if p["shape"] == "empty":
            # low scores and a 12% tail above the old threshold; no candidate
            lo_n = int(round(0.88 * len(pos)))
            score[pos[:lo_n]] = rng.uniform(0.01, 0.38, lo_n).astype(np.float32)
            if lo_n < len(pos):
                score[pos[lo_n:]] = rng.uniform(0.82, 1.0,
                                                 len(pos) - lo_n).astype(np.float32)
            continue
        k = min(int(round(p["d"] * len(pos))), len(pos))
        pick = rng.choice(pos, size=k, replace=False)
        if p["shape"] == "masked":
            score[pick] = rng.uniform(0.62, 0.78, k).astype(np.float32)
        elif p["shape"] == "flip":
            score[pick] = rng.uniform(0.41, 0.58, k).astype(np.float32)
        else:
            k_lo = k // 2
            score[pick[:k_lo]] = rng.uniform(0.41, 0.58, k_lo).astype(np.float32)
            score[pick[k_lo:]] = rng.uniform(0.62, 0.78,
                                             k - k_lo).astype(np.float32)
        rest = np.setdiff1d(pos, pick, assume_unique=False)
        # keep all remaining rows outside (0.40, 0.80]
        below = rest[rng.random(len(rest)) < 0.88]
        above = np.setdiff1d(rest, below, assume_unique=False)
        if len(below):
            score[below] = rng.uniform(0.01, 0.38, len(below)).astype(np.float32)
        if len(above):
            score[above] = rng.uniform(0.82, 1.0, len(above)).astype(np.float32)

    n_groups = total // DAYS_PER_GROUP + 1
    gid = (np.arange(total, dtype=np.int32) // DAYS_PER_GROUP).astype(np.int32)
    cline = np.argsort(code_of, kind="stable").astype(np.int32)
    cptr = np.zeros(len(plans) + 1, dtype=np.int64)
    np.cumsum(n_c, out=cptr[1:])
    override = rng.random(n_groups) < OVERRIDE_P
    store = RelStore(score, code_of, cline, cptr, gid, override, build_index=True)
    ov = override[store.gid]
    sigma = ((store.score > OLD) & ~ov).astype(np.int8)
    sigma += (store.score > AUX).astype(np.int8)
    sigma = np.where(ov, np.int8(-1), sigma).astype(np.int8)
    return store, sigma


def maintain(sigma, pos, sv, delta):
    if pos.size == 0:
        return
    m = sv >= 0
    sigma[pos[m]] = sv[m] + np.int8(delta)


def mask_into_sv(sigma, src, cnt, buf, out):
    if not cnt:
        return 0, None
    sv = sigma[src[:cnt]]
    mk = buf.b1[:cnt]
    np.equal(sv, S_STAR, out=mk)
    keep = int(np.count_nonzero(mk))
    return M._compact(mk, src[:cnt], keep, out, "fast"), sv


def scan_into(store, code, buf, how="fast"):
    lo, hi = int(store.cptr[code]), int(store.cptr[code + 1])
    v = store.score_c[lo:hi]
    m = buf.b1[:hi - lo]
    np.greater(v, NEW, out=m)
    np.less_equal(v, OLD, out=buf.b2[:hi - lo])
    np.logical_and(m, buf.b2[:hi - lo], out=m)
    cnt = int(np.count_nonzero(m))
    return M._compact(m, store.cline[lo:hi], cnt, buf.o1, how)


def gather_into(store, cand, buf, how="fast"):
    k = len(cand)
    if not k:
        return 0
    vals = M._gather(store.score, cand, buf.f32[:k], how)
    m = buf.b1[:k]
    np.greater(vals, NEW, out=m)
    np.less_equal(vals, OLD, out=buf.b2[:k])
    np.logical_and(m, buf.b2[:k], out=m)
    cnt = int(np.count_nonzero(m))
    return M._compact(m, cand, cnt, buf.o1, how)


def verify_emit_R(store, sigma, code, ov8, buf, how):
    kscan = scan_into(store, code, buf, how)
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def verify_emit_B(store, sigma, cand, ov8, buf, how):
    kscan = gather_into(store, cand, buf, how)
    cnt, sv = mask_into_sv(sigma, buf.o1, kscan, buf, buf.o2)
    fresh = M.emit_into(ov8, buf.o2, cnt, buf)
    return fresh, kscan, cnt, sv


def arm_R(store, sigma, code, ov8, buf, delta, how):
    fresh, kscan, cnt, sv = verify_emit_R(store, sigma, code, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


def arm_B(store, sigma, code, ov8, buf, delta, how):
    cand = store.band(code, NEW, OLD)
    fresh, kscan, cnt, sv = verify_emit_B(store, sigma, cand, ov8, buf, how)
    if sv is not None:
        maintain(sigma, buf.o1[:kscan], sv, delta)
    return fresh, kscan, cnt


def check_cell(store, sigma0, sigma, ov8, buf, code):
    lo, hi = int(store.cptr[code]), int(store.cptr[code + 1])
    lid = store.cline[lo:hi]
    v = store.score[lid]
    ov = store.override[store.gid[lid]]
    old = ((v > OLD) & ~ov) | (v > AUX)
    new = ((v > NEW) & ~ov) | (v > AUX)
    gt = np.sort(lid[old != new]).astype(np.int32)
    cand = store.band(code, NEW, OLD)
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
        else:
            fresh, ks, cn = arm_B(store, sigma, code, ov8, buf, DELTA_SIG, how_B)
            path, kseen = "B", int(len(cand))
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


def run_block(jobs, reps, rng):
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
    buf = Buf2(n_max, k_max)
    band, ref_us = quiet_band()
    print("store %d rows (%.1f MB score), %d cells, index %.2fs %.1f MB, "
          "build %.1fs, ref %.0f us"
          % (store.n_l, store.n_l * 4 / 1e6, len(plans), store.index_seconds,
             store.index_bytes / 1e6, build_s, ref_us * 1e6), flush=True)

    cells = []
    for ci, p in enumerate(plans):
        rng = np.random.default_rng(a.order_seed * 100003 + ci * 131 + 7)
        code = ci
        chk, cand = check_cell(store, sigma0, sigma, ov8, buf, code)
        if not chk["ok"]:
            raise SystemExit("check failed at %s: %r" % (p["tag"], chk))
        k = int(len(cand))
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
        }
        tot = run_block(jobs, a.reps, rng)
        ref1 = M.environment()

        def st_maint(cand=cand, sig_band=sig_band):
            maintain(sigma, cand, sig_band, DELTA_SIG)

        sjobs = {
            "Q": (lambda c=code: store.band(c, NEW, OLD), lambda: None),
            "R_ve": (lambda c=code, h=how_R: verify_emit_R(store, sigma, c, ov8, buf, h), reset),
            "B_ve": (lambda cd=cand, h=how_B: verify_emit_B(store, sigma, cd, ov8, buf, h), reset),
            "MAINT": (st_maint, reset),
        }
        stg = run_block(sjobs, a.stage_reps, rng)

        n = store.scope_len(code)
        cell = dict(tag=p["tag"], scope=p["scope"], shape=p["shape"],
                    dens=p["dens"], d=p["d"], n=int(n), k=k,
                    dens_obs=k / max(n, 1), flips=int(chk["arms"]["R"]["flips"]),
                    check=chk,
                    t={kk: [float(x) for x in v] for kk, v in tot.items()},
                    stage={kk: [float(x) for x in v] for kk, v in stg.items()},
                    drift=float(ref1 / ref0), ref_us=float(ref0 * 1e6))
        cells.append(cell)
        rR, rB = float(np.median(tot["R"])), float(np.median(tot["B"]))
        sQ, sRv, sBv, sM = (float(np.median(stg[x])) for x in STAGES)
        print("%-22s n %6d k %6d fl %6d | R %8.1f B %8.1f | B/R %6.3f | "
              "Q %5.1f Rve %7.1f Bve %7.1f mt %6.1f | %s"
              % (p["tag"], n, k, cell["flips"], rR, rB, rB / rR,
                 sQ, sRv, sBv, sM),
              flush=True)

    res = dict(order_seed=int(a.order_seed), seed=int(a.seed), reps=int(a.reps),
               stage_reps=int(a.stage_reps), plans=plans,
               store=dict(n_l=int(store.n_l), index_seconds=float(store.index_seconds),
                          index_bytes=int(store.index_bytes), build_seconds=float(build_s),
                          index_bytes_per_row=store.index_bytes / store.n_l),
               generator=dict(name="relative-score-v1", schema="tier, normalized score, override",
                              rule="score > lambda", thresholds=dict(new=NEW, old=OLD,
                              aux=AUX), s_star=S_STAR, delta_sig=DELTA_SIG,
                              densities={k: v for k, v in DENS}, seed=SEED),
               env=dict(ref_us=ref_us * 1e6, quiet_band=list(band)),
               cells=cells)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1)
    print("wrote %s" % a.out)
    return 0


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


def fit_tuple(cells):
    """Fit verification-only linear costs from stage medians:
         R_ve = F_R + c_R n,   B_ve = F_B + c_B k
    and return kappa, dp, n0."""
    ns = np.array([c["n"] for c in cells], float)
    ks = np.array([c["k"] for c in cells], float)
    rv = np.array([c["stages"]["R_ve"]["p50"]["med"] for c in cells], float)
    bv = np.array([c["stages"]["B_ve"]["p50"]["med"] for c in cells], float)
    cR, FR = np.polyfit(ns, rv, 1)       # us per row, us
    cB, FB = np.polyfit(ks, bv, 1)       # us per candidate, us
    kappa = float(cR / cB)
    dp = float((FB - FR) / cB)
    return dict(c_R_us_per_row=float(cR), c_B_us_per_cand=float(cB),
                F_R_us=float(FR), F_B_us=float(FB),
                kappa=kappa, dp=dp, n0=float(dp / kappa) if kappa else None,
                fit_R2=float(1.0 - np.sum((rv - (FR + cR * ns)) ** 2) /
                             max(np.sum((rv - rv.mean()) ** 2), 1e-18)),
                fit_B2=float(1.0 - np.sum((bv - (FB + cB * ks)) ** 2) /
                             max(np.sum((bv - bv.mean()) ** 2), 1e-18)))


def agg_cell(cs):
    c0 = cs[0]
    out = {k: c0[k] for k in ("tag", "scope", "shape", "dens", "d", "n", "k",
                              "dens_obs", "flips")}
    T = {a: [np.asarray(c["t"][a], float) for c in cs] for a in ARMS}
    S = {s: [np.asarray(c["stage"][s], float) for c in cs] for s in STAGES}
    arms = {}
    for a in ARMS:
        p50 = [float(np.median(t)) for t in T[a]]
        p99 = [float(np.percentile(t, 99)) for t in T[a]]
        mean = [float(t.mean()) for t in T[a]]
        total = [float(t.sum()) for t in T[a]]
        arms[a] = dict(p50=med_range(p50), p99=med_range(p99),
                       mean=med_range(mean), total=med_range(total))
    stages = {}
    for s in STAGES:
        stages[s] = dict(p50=med_range([float(np.median(t)) for t in S[s]]),
                         mean=med_range([float(t.mean()) for t in S[s]]))
    diffs, ratios = [], []
    for tR, tB in zip(T["R"], T["B"]):
        diffs.append(tB - tR)
        ratios.append(tB / np.maximum(tR, 1e-12))
    pd_, pr = np.concatenate(diffs), np.concatenate(ratios)
    paired = dict(n=int(len(pd_)), diff_med=float(np.median(pd_)),
                  diff_ci=list(boot_ci(pd_)), ratio_med=float(np.median(pr)),
                  ratio_ci=list(boot_ci(pr)),
                  frac_B_cheaper=float(np.mean(pd_ < 0)),
                  per_process=[dict(diff_med=float(np.median(d)),
                                    ratio_med=float(np.median(r)))
                               for d, r in zip(diffs, ratios)])
    out.update(arms=arms, stages=stages, paired_BR=paired,
               drift=med_range([c["drift"] for c in cs]))
    return out


def cmd_agg(a):
    res = [json.load(io.open(f, encoding="utf-8")) for f in a.files]
    n = len(res[0]["cells"])
    for r in res:
        assert len(r["cells"]) == n
        assert [c["tag"] for c in r["cells"]] == [c["tag"] for c in res[0]["cells"]]
    cells = [agg_cell([r["cells"][i] for r in res]) for i in range(n)]
    # Timing table only.  The Eq. (9) hit-rate check is a separate frozen-tuple
    # held-out sweep in exp/second_generator_criterion.py; fitting a line to
    # the whole-obligation cells here would mix mask/emit shape effects into
    # the two path constants and answer a different question.
    for c in cells:
        c["band_wins_whole"] = bool(c["paired_BR"]["ratio_med"] < 1.0)
    nonempty = [c for c in cells if c["k"] > 0]
    summary = dict(nonempty_cells=len(nonempty),
                   band_wins_whole=sum(c["band_wins_whole"] for c in nonempty),
                   timing_cells=len(cells),
                   criterion_check="exp/out/second_generator_criterion.json")
    out = dict(processes=[dict(order_seed=r["order_seed"], reps=r["reps"],
                               stage_reps=r["stage_reps"], env=r["env"],
                               store=r["store"], generator=r["generator"])
                          for r in res],
               n_proc=len(res), summary=summary, cells=cells)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)

    print("processes %d, %d cells, summary %s" % (len(res), len(cells),
          json.dumps(summary)))
    print("%-22s %6s %6s %5s | %8s %8s | %6s %-15s"
          % ("cell", "n", "k", "fl", "R p50", "B p50", "B/R", "B/R 95% CI"))
    for c in cells:
        A = c["arms"]
        print("%-22s %6d %6d %5d | %8.1f %8.1f | %6.3f %6.3f-%-6.3f"
              % (c["tag"], c["n"], c["k"], c["flips"],
                 A["R"]["p50"]["med"], A["B"]["p50"]["med"],
                 c["paired_BR"]["ratio_med"], c["paired_BR"]["ratio_ci"][0],
                 c["paired_BR"]["ratio_ci"][1]))
    print("summary", json.dumps(summary))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--reps", type=int, default=60)
    r.add_argument("--stage-reps", type=int, default=40)
    r.add_argument("--order-seed", type=int, default=1)
    r.add_argument("--seed", type=int, default=SEED)
    r.add_argument("--scopes", default=None)
    r.add_argument("--shapes", default=None)
    r.add_argument("--dens", default=None)
    r.set_defaults(fn=cmd_run)
    g = sub.add_parser("agg")
    g.add_argument("--out", required=True)
    g.add_argument("files", nargs="+")
    g.set_defaults(fn=cmd_agg)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())