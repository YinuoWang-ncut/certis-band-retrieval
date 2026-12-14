# -*- coding: utf-8 -*-
"""One instance, one engine, two band designs: exact b-tree against lossy BRIN.

Why this exists
---------------
The paper's band path is an in-process structure.  The obvious reviewer question
is whether the claim survives in an engine that ships a band index.  PostgreSQL
16.4 ships one: BRIN, page-level min/max, which is band retrieval with false
positives rather than an exact candidate list.  This script prices it.

Instance
--------
A claim table (claim, code, amt, units) laid out in (code, units) order, so the
affected scope is contiguous, plus the published MUE caps.  The runs reported in
the paper use the 2,848,615-line instance (17,741 codes) and 600 cap corrections,
each a doubling (band = [cap, 2cap), Family A of Sect. 6.4).

Three physical designs, three tables with identical rows:
  t_r   index on (code)                -- path R: read the scope, filter the band
  t_b   index on (code, units)         -- exact band: the index returns candidates
  t_br  BRIN (code, units) at p pages per range -- lossy band, rechecked on heap

Two things this measurement must state, or it is misleading:
  * with the (code) b-tree present the planner never reads the BRIN index; the
    b-tree arm and the BRIN arm have to be run on separate tables, and the BRIN
    table carries no competing index;
  * the timing is a client round trip (psql timing), the same accounting as the
    per-call floor in exp/prototype/w13, so it includes the engine's own
    per-statement cost, which is what the paper's Delta p describes.

Usage
-----
    CERTIS_PG_DSN="host=127.0.0.1 port=54329 user=postgres dbname=brin" \
    python exp/brin_same_instance.py --lines lines.csv --mue mue.csv --out exp/out/brin_same_instance.json

Both CSVs are the reader's own: they are not redistributed here (the claim lines
are generated and the caps are CMS property).  The script writes what it saw and
refuses to quote a plan it did not read.
"""
import argparse, io, json, os, re, subprocess, sys

PSQL = os.environ.get("CERTIS_PSQL", "psql")
DSN = os.environ.get("CERTIS_PG_DSN", "host=127.0.0.1 port=5432 user=postgres dbname=brin")
PPR = (1, 4, 16, 64)


def psql(sql, tuples=False):
    cmd = [PSQL, "-X", "-q"] + (["-t", "-A", "-F", ","] if tuples else [])
    cmd += [DSN]
    r = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-2000:])
        raise SystemExit("psql failed")
    return r.stdout


def load(lines, mue):
    psql("DROP TABLE IF EXISTS lines, mue, t_r, t_b, t_br;")
    psql("""CREATE TABLE lines(claim int, code int, amt real, units int);
CREATE TABLE mue(code int, cap int);
\\copy lines FROM '%s' WITH (FORMAT csv, HEADER true)
\\copy mue FROM '%s' WITH (FORMAT csv, HEADER true)""" % (lines, mue))
    for t in ("t_r", "t_b", "t_br"):
        psql("CREATE TABLE %s AS SELECT * FROM lines ORDER BY code, units;" % t)
    psql("CREATE INDEX tr_code ON t_r(code);"
         " CREATE INDEX tb_cu ON t_b(code, units);")
    psql("VACUUM ANALYZE;")


def corrections(mue, n):
    out = []
    for line in io.open(mue, encoding="utf-8").read().splitlines()[1:]:
        c, a = [int(x) for x in line.split(",")[:2]]
        if a > 0:
            out.append((c, a, 2 * a))
    return out[:n]


def time_arm(tbl, corr, tag):
    sql = ["\\timing on", "\\o /dev/null"]
    for c, a, b in corr:
        sql.append("SELECT count(*) FROM %s WHERE code=%d AND units>=%d AND units<%d;" % (tbl, c, a, b))
    out = psql("\n".join(sql) + "\n")
    xs = [float(m.group(1)) * 1000.0 for m in re.finditer(r"Time:\s*([\d.]+)\s*ms", out)]
    if len(xs) != len(corr):
        raise SystemExit("%s: %d of %d statements timed" % (tag, len(xs), len(corr)))
    xs.sort()
    return {"p50_us": round(xs[len(xs) // 2], 1), "p90_us": round(xs[int(len(xs) * 0.9)], 1), "n": len(xs)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--mue", required=True)
    ap.add_argument("--corrections", type=int, default=600)
    ap.add_argument("--out", default="exp/out/brin_same_instance.json")
    a = ap.parse_args()

    load(a.lines, a.mue)
    corr = corrections(a.mue, a.corrections)
    rows = int(psql("SELECT count(*) FROM t_r;", tuples=True).strip().split(",")[0])
    codes = int(psql("SELECT count(DISTINCT code) FROM t_r;", tuples=True).strip().split(",")[0])
    res = {"instance": {"rows": rows, "codes": codes, "corrections": len(corr),
                        "band": "[cap, 2cap)", "pages_per_range": list(PPR)},
           "arms": {}}

    res["arms"]["R"] = time_arm("t_r", corr, "R")
    res["arms"]["B"] = time_arm("t_b", corr, "B")

    for p in PPR:
        psql("DROP INDEX IF EXISTS tbr_cu; DROP INDEX IF EXISTS tbr_code;")
        psql("CREATE INDEX tbr_cu ON t_br USING brin (code, units) WITH (pages_per_range=%d);" % p)
        psql("VACUUM ANALYZE t_br;")
        kb = float(psql("SELECT pg_relation_size('tbr_cu')/1024.0;", tuples=True).strip().split(",")[0])
        c, lo, hi = corr[0]
        plan = psql("EXPLAIN (ANALYZE, BUFFERS) SELECT count(*) FROM t_br "
                    "WHERE code=%d AND units>=%d AND units<%d;" % (c, lo, hi))
        if "Bitmap Index Scan on tbr_cu" not in plan and "Index Scan using tbr_cu" not in plan:
            raise SystemExit("BRIN was not read at pages_per_range=%d; the timing would be a b-tree" % p)
        fp = re.search(r"Rows Removed by (?:Index )?Recheck: ?(\d+)", plan) or re.search(r"Rows Removed by Filter: ?(\d+)", plan)
        res["arms"]["BRIN%d" % p] = dict(time_arm("t_br", corr, "BRIN%d" % p),
                                         index_kb=round(kb, 1),
                                         rows_rechecked=int(fp.group(1)) if fp else None)

    r = res["arms"]["R"]["p50_us"]
    for k, v in res["arms"].items():
        v["ratio"] = round(v["p50_us"] / r, 3)
    dst = a.out if os.path.isabs(a.out) else os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), a.out)
    io.open(dst, "w", encoding="utf-8", newline="\n").write(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print("rows=%d codes=%d corrections=%d" % (rows, codes, len(corr)))
    for k in ("R", "B") + tuple("BRIN%d" % p for p in PPR):
        v = res["arms"][k]
        print("  %-7s p50 %8.1f us  ratio %5.3f  index %s KB"
              % (k, v["p50_us"], v["ratio"], v.get("index_kb", "-")))
    print("wrote " + dst)


if __name__ == "__main__":
    main()
