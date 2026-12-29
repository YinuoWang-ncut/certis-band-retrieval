# -*- coding: utf-8 -*-
import io
p = r'D:\tmp\pvl_repo_r7\tools\acceptance_map.py'
s = io.open(p, encoding='utf-8').read()
pairs = [
    ('"Table 6 - real correction streams, two families (Sect. 6.3)"',
     '"Artifact Table A13 - real correction streams, two families (App. A)"'),
    ('"Table 7 - the two calibration tuples (Sect. 6.4)"',
     '"Table 6 - the two calibration tuples (Sect. 6.4)"'),
    ('"Table 8 - the tail of the decision distribution (Sect. 6.4)"',
     '"Artifact Table A14 - the tail of the decision distribution (Sect. 6.4)"'),
    ('"Table 9 - baselines: always-R, always-B, cutoff 0.25, criterion (Sect. 6.4)"',
     '"Table 7 - baselines: always-R, always-B, cutoff 0.25, criterion (Sect. 6.4)"'),
    ('"Table 10 - 25 external scopes, 4 DME and 21 SDUD (Sect. 6.5)"',
     '"Table 8 - 25 external scopes, 4 DME and 21 SDUD (Sect. 6.5)"'),
    ('"Table 11 - the six scalars at 412,875 rows (Sect. 6.6)"',
     '"Table 9 - the six scalars at 412,875 rows (Sect. 6.6)"'),
]
for o, n in pairs:
    assert s.count(o) == 1, o
    s = s.replace(o, n)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('map headings renumbered')