"""Generate the small synthetic corpus that ships with this archive.

Why a second corpus exists
--------------------------
The 27 CMS releases cannot be redistributed: the CPT-derived tables are AMA
property, and `data/fetch.py` downloads them under CMS's terms.  A package whose
only instance is one a reviewer must build from a 250 MB download, a CPU with
CPT licences and a network, is a package whose pipeline nobody runs.  So this
script writes a second instance that carries no CMS content at all: integer
codes, units, amounts and a rule table, generated from one seed, small enough to
read and small enough to ship.

What it is not.  It is not a sample of the CMS tables and it does not reproduce
their counts — it is a *shape*, placed where the paper's argument lives: a code
population skewed enough that some scopes sit above the 959-row floor and some
below it, caps close enough to the judged quantity that a one-step move has a
non-empty band, an override flag so the band is a superset rather than the
answer, and corrections in the published ratio (53 up to 4 down).

The shipped CSVs are the corpus.  This file is their provenance record, not a
build step: re-running it is only needed to change the instance, and it is not
on `reproduce.py`'s path because a corpus that is regenerated is not the corpus
the numbers were checked against.

    python data/synth/make_corpus.py          # rewrites data/synth/*.csv
"""
import csv
import hashlib
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261207          # the instance; not the paper's 20261105
N_CODES = 200
N_GROUPS = 9000
MAX_LINES = 4
N_CAP_RULES = 24
N_PAIRS = 40


def _lines(rng):
    """Line count per claim group: 1 + Poisson(1.2), clipped at 4.  The corpus
    averages 1.67 lines per group; 4 is the point where a group stops being a
    claim and starts being a batch."""
    k = 1 + rng.poisson(1.2, N_GROUPS)
    return np.clip(k, 1, MAX_LINES).astype(np.int32)


def build():
    rng = np.random.default_rng(SEED)
    k = _lines(rng)
    n_l = int(k.sum())
    gid = np.repeat(np.arange(N_GROUPS, dtype=np.int32), k)

    # Code popularity: Zipf(1.05) over the universe, which is what makes the
    # scope distribution the paper's object.  Distinct codes within a group --
    # a claim does not bill one code twice.
    w = 1.0 / np.power(np.arange(1, N_CODES + 1, dtype=np.float64), 1.05)
    p = w / w.sum()
    code = np.empty(n_l, dtype=np.int32)
    lo = 0
    for g, cnt in enumerate(k):
        pick = rng.choice(N_CODES, size=int(cnt), replace=False, p=p)
        code[lo:lo + cnt] = pick
        lo += cnt
    order = np.lexsort((code, gid))
    gid, code = gid[order], code[order]

    # Units: one Poisson rate per code, so a cap is a real per-code quantity
    # rather than one global constant.  Amounts are the monetary axis (regimes
    # b and c), log-normal around $120 as the CMS line-item distribution is.
    lam = 2.0 + 4.0 * rng.random(N_CODES)
    unit = (1 + rng.poisson(lam[code])).astype(np.int16)
    amt = np.round(np.exp(rng.normal(np.log(120.0), 1.05, n_l)), 2).astype(np.float32)

    override = rng.random(N_GROUPS) < 0.18       # 18% of groups, as measured
    dates = rng.integers(0, 365, n_l).astype(np.int32)
    del_ = np.where(rng.random(n_l) < 0.344, rng.integers(0, 365, n_l), -1)
    del_ = np.where(del_ < dates, dates + rng.integers(1, 60, n_l), del_)

    # Caps at the 75th percentile of the code's own units: high enough that a
    # one-step move cuts a band, low enough that the band holds more than an
    # empty slice.
    freq = np.bincount(code, minlength=N_CODES)
    cap_codes = np.argsort(-freq)[:N_CAP_RULES].astype(np.int32)
    cap_of_code = np.full(N_CODES, -1, dtype=np.int32)
    for c in cap_codes:
        v = unit[code == c]
        cap_of_code[c] = int(np.clip(np.percentile(v, 75), 1, 20))

    pair_codes = []
    seen = set()
    for _ in range(N_PAIRS):
        a, b = rng.choice(cap_codes[:40], size=2, replace=False)
        key = (int(min(a, b)), int(max(a, b)))
        if key in seen:
            continue
        seen.add(key)
        pair_codes.append(key)

    return dict(gid=gid, code=code, unit=unit, amt=amt, override=override,
                dates=dates, del_=del_, cap_of_code=cap_of_code,
                pair_codes=pair_codes, n_l=n_l, freq=freq)


def corrections(d, rng):
    """Corrections in the published mix: 53 up to 4 down, a step that is a
    small multiple, pair additions, and one row per aggregate regime."""
    out = []
    caps = [int(c) for c in np.flatnonzero(d["cap_of_code"] >= 0)]
    # Every cap code gets one move, then the busiest ones are re-moved: a
    # release edits a rule once, but a stream revisits it.
    pool = caps + [int(c) for c in np.argsort(-d["freq"])[:20] if int(c) in caps] * 2
    for c in pool[:75]:
        old = int(d["cap_of_code"][c])
        if rng.random() < 0.93:
            step = float(rng.choice([1.0, 2.0, 2.0, 3.0]))
            new = max(old + 1, int(round(old * step)))
        else:
            new = max(1, old - 1)
        if new == old:
            new = old + 1
        out.append(("cap", c, -1, -1, old, new))
    for i, (a, b) in enumerate(d["pair_codes"]):
        if i % 2 == 0:
            out.append(("pair", -1, a, b, 0, 1))
    for c in caps[:3]:
        out.append(("rel", c, -1, -1, 1.0, 1.1))
    out.append(("global", -1, -1, -1, 1.0, 1.05))
    return out


def write(d):
    def sha(path):
        with io.open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    with io.open(os.path.join(HERE, "synth_claims.csv"), "w", newline="",
                 encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lid", "gid", "code", "units", "amt", "override", "eff", "del"])
        for i in range(d["n_l"]):
            w.writerow([i, int(d["gid"][i]), int(d["code"][i]), int(d["unit"][i]),
                        "%.2f" % float(d["amt"][i]),
                        int(d["override"][d["gid"][i]]), int(d["dates"][i]),
                        int(d["del_"][i])])
    with io.open(os.path.join(HERE, "synth_rules.csv"), "w", newline="",
                 encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "cap_units"])
        for c in np.flatnonzero(d["cap_of_code"] >= 0):
            w.writerow([int(c), int(d["cap_of_code"][c])])
    with io.open(os.path.join(HERE, "synth_pairs.csv"), "w", newline="",
                 encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["c1", "c2"])
        for a, b in d["pair_codes"]:
            w.writerow([a, b])

    rng = np.random.default_rng(SEED + 1)
    corrs = corrections(d, rng)
    with io.open(os.path.join(HERE, "synth_corrections.csv"), "w", newline="",
                 encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "code", "c1", "c2", "old", "new"])
        for row in corrs:
            w.writerow(list(row))

    sizes = {}
    for name in ("synth_claims.csv", "synth_rules.csv", "synth_pairs.csv",
                 "synth_corrections.csv"):
        sizes[name] = {"bytes": os.path.getsize(os.path.join(HERE, name)),
                       "sha256": sha(os.path.join(HERE, name))}
    meta = {"seed": SEED, "n_codes": N_CODES, "n_groups": N_GROUPS,
            "n_lines": d["n_l"], "n_cap_rules": int((d["cap_of_code"] >= 0).sum()),
            "n_pairs": len(d["pair_codes"]), "n_corrections": len(corrs),
            "withheld": "no CMS record, no CPT descriptor, no beneficiary data",
            "files": sizes}
    with io.open(os.path.join(HERE, "synth_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(meta, indent=2, sort_keys=True))


if __name__ == "__main__":
    d = build()
    write(d)
