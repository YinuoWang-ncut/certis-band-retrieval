#!/usr/bin/env python3
"""P0-3: leave-one-cell-out refit of the linear engine cost model.

For each engine (SQLite, PostgreSQL), fit T_R = F_R + c_R*n and
T_B = F_B + c_B*k on 11 of the 12 whole-obligation cells, predict the
held-out cell with k + dp < kappa*n, and record agreement.  Also re-fits on
all 12 cells (the in-sample numbers in Table A3).  Writes
exp/out/engine_loo.json.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')


def fit(rs, idx):
    n = np.array([rs[i]['n'] for i in idx], float)
    k = np.array([rs[i]['k'] for i in idx], float)
    tR = np.array([rs[i]['R_p50_us'] for i in idx], float)
    tB = np.array([rs[i]['B_p50_us'] for i in idx], float)
    cR, FR = np.polyfit(n, tR, 1)
    cB, FB = np.polyfit(k, tB, 1)
    return float(cR), float(FR), float(cB), float(FB)


def main():
    out = {}
    for eng, fn in (('SQLite', 'sqlite_obligation.json'), ('PostgreSQL', 'pg_obligation.json')):
        rs = json.load(open(os.path.join(OUT, fn)))['rows_data']
        meas = [r['B_p50_us'] < r['R_p50_us'] for r in rs]
        cR, FR, cB, FB = fit(rs, range(12))
        kap = full_kap = cR / cB
        dp = full_dp = (FB - FR) / cB
        full_ok = [bool((rs[i]['k'] + dp < kap * rs[i]['n']) == meas[i]) for i in range(12)]
        folds = []
        for i in range(12):
            idx = [j for j in range(12) if j != i]
            cR, FR, cB, FB = fit(rs, idx)
            kap = cR / cB
            dp = (FB - FR) / cB
            pred_b = bool(rs[i]['k'] + dp < kap * rs[i]['n'])
            folds.append({'held_out': rs[i]['tag'], 'n': rs[i]['n'], 'k': rs[i]['k'],
                          'measured': 'B' if meas[i] else 'S', 'predicted': 'B' if pred_b else 'S',
                          'agree': pred_b == meas[i], 'kappa': kap, 'dp': dp})
        out[eng] = {'n': 12, 'full_fit': {'kappa': full_kap, 'dp': full_dp, 'agree': sum(full_ok),
                                           'pred_B_all_misses': None},
                    'loo_agree': sum(f['agree'] for f in folds), 'folds': folds}
        out[eng]['full_fit']['agree'] = int(sum(full_ok))
        out[eng]['frozen_predictions'] = []
    for eng, d in out.items():
        rs = json.load(open(os.path.join(OUT, 'sqlite_obligation.json' if eng == 'SQLite' else 'pg_obligation.json')))['rows_data']
        K, DP = 0.21433178912801265, 127.39693895502255
        d['frozen_agree'] = sum(bool((r['k'] + DP < K * r['n']) == (r['B_p50_us'] < r['R_p50_us'])) for r in rs)
    json.dump(out, open(os.path.join(OUT, 'engine_loo.json'), 'w'), indent=1)
    for eng, d in out.items():
        print(eng, 'LOO agree', d['loo_agree'], '/12', 'full agree', d['full_fit']['agree'], '/12',
              'frozen', d['frozen_agree'], 'kappa %.3f dp %.1f' % (d['full_fit']['kappa'], d['full_fit']['dp']))
        print('  folds:', ' '.join('%s:%s' % (f['held_out'], 'Y' if f['agree'] else 'n') for f in d['folds']))


if __name__ == '__main__':
    main()