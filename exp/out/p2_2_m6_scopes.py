#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P2-2: expanded external scopes (25) with scope-level bootstrap CI."""
import json, statistics, numpy as np
from collections import defaultdict

OLD_SD = r'D:\tmp\pvl_repo_r7\exp\out\e1_sdud.json'
NEW_SD = r'E:\审稿意见\P2-2_e1_sdud_expanded.json'
OLD_DM = r'D:\tmp\pvl_repo_r7\exp\out\e1_dme_boundary.json'
NEW_DM = r'E:\审稿意见\P2-2_e1_dme_A4238.json'
OUT = r'E:\审稿意见\P2-2_m6_scopes_expanded.json'

sd_old = json.load(open(OLD_SD))
sd_new = json.load(open(NEW_SD))
dm_old = json.load(open(OLD_DM))
dm_new = json.load(open(NEW_DM))
scopes = []
for r in dm_old['rows'] + dm_new['rows']:
    n, k = r['n'], r['k']; ratio = r['ratio']
    lo = r['B_range'][0] / r['R_range'][1]
    hi = r['B_range'][1] / r['R_range'][0]
    meas = 'B' if ratio < 1 else 'R'
    crit = 'B' if k + dm_old['boundary']['delta_p'] < dm_old['boundary']['kappa'] * n else 'R'
    cut = 'B' if k / n < 0.25 else 'R'
    # period/cap metadata
    if r['code'] == 'A4238':
        period, caps = '2024q1->q2', '1->3'
    else:
        period, caps = '2024q2->q3', '4->6'
    scopes.append(dict(programme='DME', scope=r['code'], n=n, k=k, dens=k / n,
                       ratio=ratio, ci=[lo, hi], ci_kind='3-process range',
                       measured=meas, criterion=crit, cutoff=cut,
                       period=period, caps=caps, raw=r))

g = defaultdict(list)
for c in sd_old['cells'] + sd_new['cells']:
    g[(c['code'], c['dens'])].append(c)
for (code, dens), cs in sorted(g.items(), key=lambda x: (x[0][0], {'zero': 0, 'sparse': 1, 'dense': 2}[x[0][1]])):
    ratios = [c['ratio_med'] for c in cs]; r = statistics.median(ratios)
    lo = min(c['ratio_ci'][0] for c in cs); hi = max(c['ratio_ci'][1] for c in cs)
    n = cs[0]['n']; k = cs[0]['k']
    meas = 'B' if r < 1 else 'R'
    crit = 'B' if any(c.get('crit_band') for c in cs) else 'R'
    cut = 'B' if k / n < 0.25 else 'R'
    scopes.append(dict(programme='SDUD', scope=f'{code}/{dens}', n=n, k=k, dens=k / n,
                       ratio=r, ci=[lo, hi], ci_kind='shape envelope', measured=meas,
                       criterion=crit, cutoff=cut, ambiguous=bool(lo <= 1 <= hi),
                       raw=cs))

for s in scopes:
    if s['criterion'] == s['measured']:
        s['excess_criterion'] = 0.0
    else:
        s['excess_criterion'] = (1 - s['ratio']) if s['measured'] == 'B' else (s['ratio'] - 1)
    if s['cutoff'] == s['measured']:
        s['excess_cutoff'] = 0.0
    else:
        s['excess_cutoff'] = (1 - s['ratio']) if s['measured'] == 'B' else (s['ratio'] - 1)
    s['ok_criterion'] = s['criterion'] == s['measured']
    s['ok_cutoff'] = s['cutoff'] == s['measured']

summary = {
    'n_scopes': len(scopes),
    'criterion_right': sum(s['ok_criterion'] for s in scopes),
    'cutoff_right': sum(s['ok_cutoff'] for s in scopes),
    'mean_excess_criterion': sum(s['excess_criterion'] for s in scopes) / len(scopes),
    'mean_excess_cutoff': sum(s['excess_cutoff'] for s in scopes) / len(scopes),
    'dme_criterion_right': sum(s['ok_criterion'] for s in scopes if s['programme'] == 'DME'),
    'dme_cutoff_right': sum(s['ok_cutoff'] for s in scopes if s['programme'] == 'DME'),
    'sdud_criterion_right': sum(s['ok_criterion'] for s in scopes if s['programme'] == 'SDUD'),
    'sdud_cutoff_right': sum(s['ok_cutoff'] for s in scopes if s['programme'] == 'SDUD'),
    'ambiguous_scopes': sum(bool(s.get('ambiguous')) for s in scopes),
    'criteria_fail': [s['scope'] for s in scopes if not s['ok_criterion']],
    'cutoff_fail': [s['scope'] for s in scopes if not s['ok_cutoff']],
}

rng = np.random.default_rng(20261228); B = 20000; nS = len(scopes)
idx = rng.integers(0, nS, (B, nS))
okc = np.array([s['ok_criterion'] for s in scopes], float)
okk = np.array([s['ok_cutoff'] for s in scopes], float)
ec = np.array([s['excess_criterion'] for s in scopes])
ek = np.array([s['excess_cutoff'] for s in scopes])
diff_acc = okc[idx].mean(1) - okk[idx].mean(1)
diff_reg = ek[idx].mean(1) - ec[idx].mean(1)
summary['acc_diff_ci'] = [float(np.percentile(diff_acc, 2.5)), float(np.percentile(diff_acc, 97.5))]
summary['regret_saving_ci'] = [float(np.percentile(diff_reg, 2.5)), float(np.percentile(diff_reg, 97.5))]
summary['acc_criterion_ci'] = [float(np.percentile(okc[idx].mean(1), 2.5)), float(np.percentile(okc[idx].mean(1), 97.5))]
summary['acc_cutoff_ci'] = [float(np.percentile(okk[idx].mean(1), 2.5)), float(np.percentile(okk[idx].mean(1), 97.5))]

# code-level cluster bootstrap: resample NDC / DME-code clusters, keep all scopes of a cluster
clusters = defaultdict(list)
for i, s in enumerate(scopes):
    cl = ('DME', s['scope']) if s['programme'] == 'DME' else ('SDUD', s['scope'].split('/')[0])
    clusters[cl].append(i)
cl_keys = list(clusters)
cidx = np.random.default_rng(20261229).integers(0, len(cl_keys), (B, len(cl_keys)))
acc_c = []; reg_c = []
for row in cidx:
    ids = []
    for j in row:
        ids.extend(clusters[cl_keys[j]])
    ids = np.array(ids)
    acc_c.append(okc[ids].mean() - okk[ids].mean())
    reg_c.append(ek[ids].mean() - ec[ids].mean())
summary['n_clusters'] = len(cl_keys)
summary['cluster_acc_diff_ci'] = [float(np.percentile(acc_c, 2.5)), float(np.percentile(acc_c, 97.5))]
summary['cluster_regret_saving_ci'] = [float(np.percentile(reg_c, 2.5)), float(np.percentile(reg_c, 97.5))]

# strip raw arrays for output
clean = [{k: v for k, v in s.items() if k != 'raw'} for s in scopes]
json.dump(dict(summary=summary, scopes=clean), open(OUT, 'w', encoding='utf-8'), indent=1)
print(json.dumps(summary, indent=1))
for s in scopes:
    print(s['programme'], s['scope'], round(s['ratio'], 3), [round(x, 3) for x in s['ci']],
          s['measured'], s['criterion'], s['cutoff'], round(s['excess_criterion'], 3),
          round(s['excess_cutoff'], 3))