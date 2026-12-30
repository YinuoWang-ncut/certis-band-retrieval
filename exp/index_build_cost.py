#!/usr/bin/env python3
"""P0-1: one-time cost of building the band index vs. the 13,800-decision replay workload.

Measures SQLite CREATE INDEX on (code, unit) over four prefixes of the
3,253,957-row b_claims table (same engine store as Table 11), three repetitions
each (median), and compares it with the summed scope-recompute time of the 23
replay processes (13,800 decisions) read from exp/out logs.

Usage:  python exp/index_build_cost.py [--db PATH]
Writes: exp/out/index_build_cost.json
"""
import argparse, glob, json, os, sqlite3, statistics, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
SIZES = (285288, 996298, 2848615, 3253957)


def series():
    cal = sorted(glob.glob(os.path.join(OUT, 'veto_duel_rot_*.json')))
    held = sorted(glob.glob(os.path.join(OUT, 'heldout_rot_*.json')))
    allr = sorted(glob.glob(os.path.join(OUT, 'calib_series_*.json'))) + cal
    out = {}
    for name, files in (('cal', cal), ('held', held), ('allr', allr)):
        tr = tb = 0.0
        n = 0
        oracle = 0.0
        for p in files:
            d = json.load(open(p))
            for a, b in zip(d['tR'], d['tB']):
                tr += a
                tb += b
                oracle += min(a, b)
            n += len(d['tR'])
        out[name] = {'files': len(files), 'decisions': n, 'sum_TR_s': tr,
                     'sum_TB_s': tb, 'oracle_s': oracle,
                     'oracle_headroom_s': tr - oracle,
                     'median_TR_us': 1e6 * tr / n}
    return out


def measure(db):
    work = os.path.join(tempfile.gettempdir(), '_certis_idx_build_%d.db' % os.getpid())
    if os.path.exists(work):
        os.remove(work)
    c = sqlite3.connect(work)
    c.execute('ATTACH DATABASE ? AS src', (db,))
    rows = {}
    for n in SIZES:
        c.execute('DROP TABLE IF EXISTS b')
        c.execute('CREATE TABLE b (id INTEGER, code INTEGER, unit INTEGER, ovr INTEGER, sigma0 INTEGER, sigma INTEGER, verdict INTEGER)')
        c.execute('INSERT INTO b SELECT id, code, unit, ovr, sigma0, sigma, verdict FROM src.b_claims LIMIT ?', (n,))
        c.commit()
        ts = []
        for _ in range(3):
            c.execute('DROP INDEX IF EXISTS ib')
            c.commit()
            t0 = time.perf_counter()
            c.execute('CREATE INDEX ib ON b(code, unit)')
            c.commit()
            ts.append(time.perf_counter() - t0)
        rows[str(n)] = {'seconds': ts, 'median_s': statistics.median(ts)}
    c.execute('DETACH DATABASE src')
    c.close()
    os.remove(work)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=os.environ.get('PVL_DB', r'E:\tmp\pvl_sqlite_r46.db'))
    a = ap.parse_args()
    s = series()
    rows = measure(a.db)
    full = rows[str(max(SIZES))]
    allr = s['allr']
    out = {'engine': 'SQLite 3.53.1', 'db': a.db, 'index': 'CREATE INDEX ON b_claims(code, unit)',
           'reps': 3, 'sizes': rows, 'replay': s,
           'ratio_full_build_over_sum_TR': full['median_s'] / allr['sum_TR_s'],
           'ratio_full_build_over_oracle_headroom': full['median_s'] / allr['oracle_headroom_s'],
           'equiv_decisions_at_median_TR': full['median_s'] / (allr['median_TR_us'] * 1e-6)}
    json.dump(out, open(os.path.join(OUT, 'index_build_cost.json'), 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('ratio_full_build_over_sum_TR', 'ratio_full_build_over_oracle_headroom',
                                           'equiv_decisions_at_median_TR')}, indent=1))
    print('sum_TR', allr['sum_TR_s'], 'oracle_headroom', allr['oracle_headroom_s'], 'build', full['median_s'])


if __name__ == '__main__':
    main()