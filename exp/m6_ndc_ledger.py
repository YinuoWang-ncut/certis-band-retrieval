# -*- coding: utf-8 -*-
"""Table A11 ledger: the seven Medicaid SDUD NDCs behind Table 10, per density regime.

Reads exp/out/m6_scopes.json (the 21 SDUD scopes of the 25-scope table),
exp/out/e1_sdud.json (3-NDC prefix: 21 cells = 3 NDCs x 7 shapes, timed to write-back)
and exp/out/e1_sdud_expanded.json (4 further NDCs: 28 cells = 4 NDCs x 7 shapes, probe/verify only).
Writes exp/out/m6_ndc_ledger.json and prints the LaTeX rows of Table A11.
"""
import io, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')

m6 = json.load(io.open(os.path.join(OUT, 'm6_scopes.json'), encoding='utf-8'))
s3 = json.load(io.open(os.path.join(OUT, 'e1_sdud.json'), encoding='utf-8'))
se = json.load(io.open(os.path.join(OUT, 'e1_sdud_expanded.json'), encoding='utf-8'))

# which NDC codes sit behind the 3-NDC prefix file, and under which n-prefix label
prefix_of = {}
for c in s3['cells']:
    prefix_of[c['code']] = c['scope']

order = ['zero', 'sparse', 'dense']
rows = {}
for r in m6['scopes']:
    if r['programme'] == 'DME':
        continue
    code, dens = r['scope'].split('/')
    d = rows.setdefault(code, {'ndc': code, 'n': r['n'], 'k': {}, 'kn': {}, 'crit': 0, 'cut': 0, 'scored': 0,
                               'a5': prefix_of.get(code, '---')})
    d['k'][dens] = r['k']
    d['kn'][dens] = round(r['k'] / r['n'], 3)
    scored = not r.get('ambiguous', False)
    d['crit'] += int(bool(r['ok_criterion']) and scored)
    d['cut'] += int(bool(r['ok_cutoff']) and scored)
    d['scored'] += int(scored)

out = sorted(rows.values(), key=lambda x: -x['n'])
tot = {'crit': sum(x['crit'] for x in out), 'cut': sum(x['cut'] for x in out),
       'scored': sum(x['scored'] for x in out)}
json.dump({'rows': out, 'totals': tot}, io.open(os.path.join(OUT, 'm6_ndc_ledger.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

for x in out:
    print('%s & %s & %s & %s & %s & %s & %s & %s & %d & %d & %s \\\\' % (
        x['ndc'], format(x['n'], ',').replace(',', '{,}'),
        *(str(x['k'][d]) if d == 'zero' else format(x['k'][d], ',').replace(',', '{,}') for d in order),
        *(('%.3f' % x['kn'][d]) for d in order),
        x['crit'], x['cut'], x['a5']))
print('totals', tot, 'ndcs', len(out))