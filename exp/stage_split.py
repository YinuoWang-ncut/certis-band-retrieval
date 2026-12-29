#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage split of the whole obligation in one B-tree engine (review, r75).

Same store, same two tables, same durability as exp/sqlite_obligation.py.  The
two arms differ in one thing only: the index the engine may use.

  r_claims  index on (code)          path R: the engine scans the code scope
  b_claims  index on (code, unit)    path B: the engine probes the band

Both arms run the *same* statements after the probe, so the clock separates
three stages at statement boundaries and nothing else:

  probe      SELECT id ... WHERE code=? AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0
             (the mask is evaluated by the engine during the access path)
  writeback  INSERT INTO audit SELECT ... (same predicate) + UPDATE sigma/verdict
             (set-based, same predicate, both arms)
  commit     COMMIT

EXPLAIN QUERY PLAN of both probe statements is stored in the record: the claim
is that the engine executes two different access paths on identical data, not
that one query is "the same".

    python exp/stage_split.py --db E:/tmp/pvl_sqlite_r46.db --reps 20
"""
import argparse
import json
import os
import sqlite3
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import e2e_breakeven as E            # noqa: E402
import sqlite_obligation as S       # noqa: E402

DB_DEFAULT = r"E:\tmp\pvl_sqlite_r46.db"
PRED = "code=? AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0"
PROBE_R = "SELECT id FROM r_claims WHERE " + PRED
PROBE_B = "SELECT id FROM b_claims WHERE " + PRED
AUDIT = "INSERT INTO audit(id, code) SELECT id, ? FROM %s WHERE " + PRED
UPD = ("UPDATE %s SET sigma=sigma+1, verdict=verdict+CASE WHEN sigma=0 AND ovr=0 "
       "THEN 1 ELSE 0 END WHERE code=? AND unit>2 AND unit<=4 AND sigma>=0")


def reset(con, code):
    for tbl in ("r_claims", "b_claims"):
        con.execute(
            "UPDATE %s SET sigma=sigma0, verdict=0 WHERE code=? AND unit>2 AND unit<=4" % tbl,
            (code,))
    con.execute("DELETE FROM audit WHERE code=?", (code,))


def one_rep(con, arm, code):
    tbl = "r_claims" if arm == "R" else "b_claims"
    probe = PROBE_R if arm == "R" else PROBE_B
    t0 = time.perf_counter_ns()
    con.execute("BEGIN IMMEDIATE")
    ids = con.execute(probe, (code,)).fetchall()
    t1 = time.perf_counter_ns()
    con.execute(AUDIT % tbl, (code, code))
    con.execute(UPD % tbl, (code,))
    t2 = time.perf_counter_ns()
    con.execute("COMMIT")
    t3 = time.perf_counter_ns()
    return dict(probe=(t1 - t0) / 1e3, writeback=(t2 - t1) / 1e3,
                commit=(t3 - t2) / 1e3, rows=len(ids))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT)
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--out", default=os.path.join(OUT, "stage_split.json"))
    a = ap.parse_args()

    plans = E.make_plans()
    tag_to_code = {p["tag"]: i for i, p in enumerate(plans)}
    con = S.open_db(a.db)
    code0 = tag_to_code["s401/masked/sparse"]
    qp = {"R": con.execute("EXPLAIN QUERY PLAN " + PROBE_R, (code0,)).fetchall(),
          "B": con.execute("EXPLAIN QUERY PLAN " + PROBE_B, (code0,)).fetchall()}

    cells = []
    for tag in S.CELL_SPECS:
        code = tag_to_code[tag]
        for arm in ("R", "B"):
            reset(con, code)
            one_rep(con, arm, code)                    # warm-up, not recorded
            reset(con, code)
        runs = {"R": [], "B": []}
        rng = np.random.default_rng(code * 7 + 11)
        for _ in range(a.reps):
            for arm in rng.permutation(["R", "B"]):
                reset(con, code)
                runs[str(arm)].append(one_rep(con, str(arm), code))
            reset(con, code)
        got = {arm: sorted(set(x["rows"] for x in runs[arm])) for arm in ("R", "B")}
        if any(len(v) != 1 for v in got.values()) or list(got["R"]) != list(got["B"]):
            raise SystemExit("arms disagree at %s: %r" % (tag, got))
        cell = {"tag": tag, "n": plans[code]["n"], "k": int(got["R"][0]), "reps": a.reps}
        for arm in ("R", "B"):
            cell[arm] = {}
            for st in ("probe", "writeback", "commit", "rows"):
                v = np.array([x[st] for x in runs[arm]], float)
                cell[arm][st] = float(np.median(v))
            cell[arm]["total"] = sum(cell[arm][st] for st in ("probe", "writeback", "commit"))
        cell["ratio_total"] = cell["B"]["total"] / cell["R"]["total"]
        cell["ratio_probe"] = cell["B"]["probe"] / cell["R"]["probe"]
        cells.append(cell)
        print("%-22s n=%6d k=%5d  R %7.1f  B %7.1f  ratio %.3f  probeR %7.1f probeB %7.1f"
              % (tag, cell["n"], cell["k"], cell["R"]["total"], cell["B"]["total"],
                 cell["ratio_total"], cell["R"]["probe"], cell["B"]["probe"]), flush=True)
    con.close()
    doc = dict(engine="SQLite " + sqlite3.sqlite_version, db=os.path.basename(a.db),
               rows=3253957, reps=a.reps, durability="journal_mode=OFF, synchronous=OFF",
               stage_note="probe = the SELECT, mask evaluated by the engine; writeback and "
                          "audit are the same set-based statements for both arms; "
                          "state reset outside the clock",
               explain={k: [list(map(str, r)) for r in v] for k, v in qp.items()},
               cells=cells)
    with open(a.out, "w") as f:
        json.dump(doc, f, indent=1)
    print("wrote", a.out, "cells", len(cells))
    for k, v in qp.items():
        print("plan", k, v)


if __name__ == "__main__":
    main()