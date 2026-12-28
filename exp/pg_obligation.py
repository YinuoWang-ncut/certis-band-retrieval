#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Whole-obligation R vs B in PostgreSQL 16.4 on the SQLite obligation store.

Same 3,253,957-row store as exp/sqlite_obligation.py, same 12 cells
(4 scopes x masked/flip/mixed), same transaction:
BEGIN; audit INSERT; support/verdict UPDATE; COMMIT.

Two physical tables hold identical rows:
  r_claims  index on (code)          path R: scan the affected scope
  b_claims  index on (code, unit)    path B: range-probe the band
Both charge the same UPDATE and audit INSERT; synchronous_commit=off.

Requires the PostgreSQL cluster and SQLite store.  Usage:
  CERTIS_PG_PORT=54329 python exp/pg_obligation.py all --db E:/tmp/pvl_sqlite_r46.db
"""
import argparse
import csv
import io
import json
import os
import sqlite3
import subprocess
import sys
import time

import numpy as np
import psycopg2
import psycopg2.extras

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DB_DEFAULT = r"E:\tmp\pvl_sqlite_r46.db"
PG = dict(host=os.environ.get("CERTIS_PG_HOST", "127.0.0.1"),
          port=int(os.environ.get("CERTIS_PG_PORT", "54329")),
          user=os.environ.get("CERTIS_PG_USER", "postgres"),
          dbname=os.environ.get("CERTIS_PG_DB", "certis_oblig"))
CSV_DEFAULT = r"D:\tmp\pg_oblig_store.csv"

CELL_SPECS = []
for stag in ("s401", "q1", "med", "q3"):
    for shape, dens in (("masked", "sparse"), ("flip", "dense"), ("mixed", "sparse")):
        CELL_SPECS.append("%s/%s/%s" % (stag, shape, dens))


def ensure_db():
    admin = dict(PG, dbname="postgres")
    con = psycopg2.connect(**admin)
    con.autocommit = True
    cur = con.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (PG["dbname"],))
    if cur.fetchone() is None:
        cur.execute("CREATE DATABASE %s" % PG["dbname"])
    con.close()


def open_pg():
    con = psycopg2.connect(**PG)
    con.autocommit = True
    cur = con.cursor()
    cur.execute("SET synchronous_commit=off")
    cur.execute("SET jit=off")
    cur.execute("SET work_mem='256MB'")
    return con, cur


def build(sqlite_db, csv_path):
    ensure_db()
    sq = sqlite3.connect(sqlite_db)
    cur0 = sq.cursor()
    cols = cur0.execute("PRAGMA table_info(r_claims)").fetchall()
    print("sqlite schema", [(c[1], c[2]) for c in cols], flush=True)
    with io.open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for row in cur0.execute("SELECT id, code, unit, ovr, sigma0, sigma, verdict FROM r_claims"):
            w.writerow(row)
    sq.close()
    print("exported", csv_path, os.path.getsize(csv_path), flush=True)

    con, cur = open_pg()
    cur.execute("DROP TABLE IF EXISTS r_claims, b_claims, audit")
    cur.execute("""CREATE TABLE r_claims(
        id integer, code integer, unit integer, ovr integer,
        sigma0 integer, sigma integer, verdict integer)""")
    with io.open(csv_path, "r", encoding="utf-8") as f:
        cur.copy_expert("COPY r_claims FROM STDIN WITH (FORMAT csv)", f)
    cur.execute("CREATE INDEX idx_r_code ON r_claims(code)")
    cur.execute("CREATE TABLE b_claims AS TABLE r_claims")
    cur.execute("CREATE INDEX idx_b_band ON b_claims(code, unit)")
    cur.execute("CREATE TABLE audit(id integer, code integer)")
    cur.execute("ANALYZE r_claims")
    cur.execute("ANALYZE b_claims")
    cur.execute("SELECT count(*) FROM r_claims")
    n = int(cur.fetchone()[0])
    con.close()
    meta = dict(engine="PostgreSQL 16.4", rows=n, cells=len(CELL_SPECS),
                loaded_cells=CELL_SPECS)
    with open(os.path.join(OUT, "pg_obligation_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print("built", n, "rows", meta["engine"], flush=True)


def expected_flips(cur, tbl, code):
    cur.execute("SELECT count(*) FROM %s WHERE code=%%s AND unit>2 AND unit<=4 "
                "AND sigma0=0 AND ovr=0" % tbl, (code,))
    return int(cur.fetchone()[0])


def reset(cur, code):
    for tbl in ("r_claims", "b_claims"):
        cur.execute("UPDATE %s SET sigma=sigma0, verdict=0 WHERE code=%%s "
                    "AND unit>2 AND unit<=4" % tbl, (code,))
    cur.execute("DELETE FROM audit WHERE code=%s", (code,))


def check(cur, tbl, code):
    exp = expected_flips(cur, tbl, code)
    cur.execute("INSERT INTO audit SELECT id, code FROM %s WHERE code=%%s "
                "AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0" % tbl, (code,))
    cur.execute("UPDATE %s SET sigma=sigma+1, verdict=verdict+CASE WHEN sigma=0 "
                "AND ovr=0 THEN 1 ELSE 0 END WHERE code=%%s AND unit>2 "
                "AND unit<=4 AND sigma>=0" % tbl, (code,))
    cur.execute("SELECT count(*), count(DISTINCT id) FROM audit WHERE code=%s", (code,))
    got = cur.fetchone()
    cur.execute("SELECT count(*) FROM %s WHERE code=%%s AND unit>2 AND unit<=4 AND ("
                "sigma <> CASE WHEN sigma0>=0 THEN sigma0+1 ELSE sigma0 END OR "
                "verdict <> CASE WHEN sigma0=0 AND ovr=0 THEN 1 ELSE 0 END)" % tbl, (code,))
    bad = int(cur.fetchone()[0])
    ok = (int(got[0]) == exp and int(got[1]) == exp and bad == 0)
    return bool(ok), int(exp), int(got[0]), bad


def timed(cur, tbl, code):
    t0 = time.perf_counter()
    cur.execute("BEGIN")
    cur.execute("INSERT INTO audit SELECT id, code FROM %s WHERE code=%%s "
                "AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0" % tbl, (code,))
    cur.execute("UPDATE %s SET sigma=sigma+1, verdict=verdict+CASE WHEN sigma=0 "
                "AND ovr=0 THEN 1 ELSE 0 END WHERE code=%%s AND unit>2 "
                "AND unit<=4 AND sigma>=0" % tbl, (code,))
    cur.execute("COMMIT")
    return (time.perf_counter() - t0) * 1e6


def run_all(sqlite_db, reps, processes):
    import e2e_breakeven as E
    if not os.path.exists(os.path.join(OUT, "pg_obligation_meta.json")):
        raise SystemExit("run build first")
    plans = E.make_plans()
    tag_to_code = {p["tag"]: i for i, p in enumerate(plans)}
    paths = []
    for proc in range(1, processes + 1):
        out_path = os.path.join(OUT, "pg_obligation_p%d.json" % proc)
        con, cur = open_pg()
        cells = []
        for tag in CELL_SPECS:
            code = tag_to_code[tag]
            checks = {}
            for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
                reset(cur, code)
                ok, exp, got, bad = check(cur, tbl, code)
                checks[arm] = dict(ok=ok, expected=exp, got=got, bad_state=bad)
                reset(cur, code)
            if not all(v["ok"] for v in checks.values()):
                raise SystemExit("check failed at %s: %r" % (tag, checks))
            rng = np.random.default_rng(proc * 100003 + code * 131 + 7)
            times = {"R": [], "B": []}
            for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
                reset(cur, code)
                timed(cur, tbl, code)
                reset(cur, code)
            for _ in range(reps):
                order = list(rng.permutation(["R", "B"]))
                for arm in order:
                    tbl = "r_claims" if arm == "R" else "b_claims"
                    reset(cur, code)
                    times[arm].append(timed(cur, tbl, code))
            reset(cur, code)
            cur.execute("SELECT count(*) FROM b_claims WHERE code=%s", (code,))
            n = int(cur.fetchone()[0])
            cells.append(dict(tag=tag, code=code, n=n,
                              k=expected_flips(cur, "b_claims", code),
                              checks=checks, R=times["R"], B=times["B"]))
            print("proc", proc, tag, "R p50", round(float(np.median(times["R"])), 1),
                  "B p50", round(float(np.median(times["B"])), 1), flush=True)
        con.close()
        with open(out_path, "w") as f:
            json.dump(dict(proc=proc, reps=reps, cells=cells), f)
        paths.append(out_path)
    agg(os.path.join(OUT, "pg_obligation.json"), paths)


def agg(out_path, paths):
    docs = [json.load(open(p)) for p in paths]
    by_tag = {}
    for d in docs:
        for c in d["cells"]:
            by_tag.setdefault(c["tag"], []).append((d["proc"], c))
    rng = np.random.default_rng(20261228)
    rows = []
    for tag in CELL_SPECS:
        entries = sorted(by_tag[tag])
        R = np.array([x for _, c in entries for x in c["R"]], float)
        B = np.array([x for _, c in entries for x in c["B"]], float)
        ratio = B / R
        boots = []
        for _ in range(4000):
            idx = rng.integers(0, len(ratio), len(ratio))
            boots.append(float(np.median(ratio[idx])))
        rows.append(dict(
            tag=tag, n=int(entries[0][1]["n"]), k=int(entries[0][1]["k"]),
            R_p50_us=float(np.median(R)), B_p50_us=float(np.median(B)),
            R_p99_us=float(np.percentile(R, 99)), B_p99_us=float(np.percentile(B, 99)),
            ratio_p50=float(np.median(B) / np.median(R)),
            ratio_p99=float(np.percentile(B, 99) / np.percentile(R, 99)),
            ratio_paired_median=float(np.median(ratio)),
            ratio_paired_lo=float(np.percentile(boots, 2.5)),
            ratio_paired_hi=float(np.percentile(boots, 97.5)),
            band_wins=bool(np.median(B) < np.median(R)),
            checks_ok=bool(all(all(v["ok"] for v in c["checks"].values()) for _, c in entries)),
            n_reps=int(len(R))))
    doc = dict(engine="PostgreSQL 16.4",
               rows=int(max(r["n"] for r in rows)), cells=len(rows),
               reps_per_process=docs[0]["reps"], processes=len(docs),
               durability="synchronous_commit=off",
               rows_data=rows)
    doc["rows"] = int(max(r["n"] for r in rows))  # overwritten below with store rows from meta
    meta = json.load(open(os.path.join(OUT, "pg_obligation_meta.json")))
    doc["rows"] = meta["rows"]
    with open(out_path, "w") as f:
        json.dump(doc, f, indent=1)
    print("wrote", out_path, "cells", len(rows),
          "band wins", sum(r["band_wins"] for r in rows))
    for r in rows:
        print("%-18s n=%6d k=%7d R=%8.1f B=%8.1f ratio=%.3f p99=%.3f wins=%s" % (
            r["tag"], r["n"], r["k"], r["R_p50_us"], r["B_p50_us"],
            r["ratio_p50"], r["ratio_p99"], r["band_wins"]))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("all")
    a.add_argument("--db", default=DB_DEFAULT)
    a.add_argument("--csv", default=CSV_DEFAULT)
    a.add_argument("--processes", type=int, default=3)
    a.add_argument("--reps", type=int, default=30)
    a.add_argument("--skip-build", action="store_true")
    args = ap.parse_args()
    if not args.skip_build:
        build(args.db, args.csv)
    run_all(args.db, args.reps, args.processes)


if __name__ == "__main__":
    main()