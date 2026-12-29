# -*- coding: utf-8 -*-
"""r75: README release record + table map, CHANGELOG entry."""
import io, re

R = r'D:\tmp\pvl_repo_r7\README.md'
s = io.open(R, encoding='utf-8').read()


def rep(old, new, s=None):
    global _s
    pass


old_head = """Release tree `v1.0-pvldb20-r74` (`CHANGELOG.md`), the tree the PVLDB submission's numbers were produced
from. MIT for the code, not for the CMS data; the synthetic corpus this tree
ships is ours and is released under the same terms as the code. This tag (`v1.0-pvldb20-r74`) supersedes the earlier `v1.0-pvldb20` and `v1.0-pvldb20-r73`
release assets. If `exp/out/m6_scopes.json` in a copy reports criterion 22/25 or a different
interval than the paper's Table 10 (20/25, cutoff 21/25, 12/12 fresh, acc. diff CI [-0.16, +0.08]),
that copy predates r71 and is not this release; `docs/acceptance-map.md` prints the sha256 of the
file in this tree so the two can be compared without running anything."""

new_head = """Release record. Paper = `PVLDB20_EAB_BandRetrieval_r75.pdf` (13 pages, references
start on page 13); tree = tag `v1.0-pvldb20-r75`; archive =
`certis_v1.0-pvldb20-r75.zip`, byte count and SHA-256 as printed in
`docs/RELEASE.txt` and in the release page notes, both computed by
`tools/release_record.py` from the same tag that the PDF was built against. Every figure and
table in the paper is generated from this tree by the commands in
`docs/claim-to-code.md`; `python reproduce.py --no-data` re-derives the corpus-free ones.
MIT for the code, not for the CMS data; the synthetic corpus this tree ships is
ours and is released under the same terms as the code. This tag supersedes
`v1.0-pvldb20`, `v1.0-pvldb20-r73` and `v1.0-pvldb20-r74`. If
`exp/out/m6_scopes.json` in a copy reports criterion 22/25 or a different inter val
than the paper's 25-scope table (20/25, cutoff 21/25, 18/18 scored, 12/12 fresh,
acc. diff CI [-0.16, +0.08]), that copy predates r71 and is not this release;
`docs/acceptance-map.md` prints the sha256 of the file in this tree so the two
can be compared without running anything."""

assert s.count(old_head) == 1
s = s.replace(old_head, new_head)

old_tab = """Table numbers. Everything below is referenced to the submitted PDF (r73):
Table 8 is the criterion net time by scope size (tail buckets, 13,800
leave-one-process-out decisions; `exp/out/p2_r6_tail.json`), Table 9 the
three baselines per calibration set, Table 10 the 25 external scopes
(`exp/out/m6_scopes.json`), and Table 11 the six-cell replay table at
n = 412,875 (the cross-layout matrix that was Table 9 in r71 is now two
numbers in the §6.4 text). The 12-cell"""

new_tab = """Table numbers (r75). The paper carries ten numbered tables: 1-2 the system
ledger, 3 notation, 4 end-to-end certification, 5 the matched IVM arms, 6 the two
calibration records, 7 the three baselines per calibration set, 8 the 25 external
scopes (`exp/out/m6_scopes.json`), 9 the six-cell replay table at n = 412,875.
Two summary tables moved into the artifact appendix in r75 and are now
Tables A13 (per-release MUE ledger; `exp/out/p2_r6_tail.json` no longer holds it,
`exp/out/paper_tables.json` does) and A14 (criterion net time by scope size,
13,800 leave-one-process-out decisions). The 12-cell"""

assert s.count(old_tab) == 1
s = s.replace(old_tab, new_tab)

s = s.replace("""A7 the dev/test refit, A8-A10 the LOO margin bins, calibration and regret CDF, A11 the seven-NDC ledger behind Table 10). Entries written before r70 keep the table
numbers they were written with; read "Table 10" there as "Appendix Table A3"
and "Tab. 9 / second programme" as "Appendix Table A1".""",
"""A7 the dev/test refit, A8-A10 the LOO margin bins, calibration and regret CDF, A11 the seven-NDC ledger behind the 25-scope table, A12 the stage split inside SQLite, A13-A14 the two summary tables moved out of the main text). Entries written before r70 keep the table
numbers they were written with; read "Table 10" there as "Appendix Table A3"
and "Tab. 9 / second programme" as "Appendix Table A1", and the r73-era
"Table 8 / 9 / 10 / 11" as today's 7 / 8 / A14 / 9.""")

# the older sections still say r73-era numbers; add a governing note where the
# reconciliation paragraph sits
s = s.replace("""One-key reconciliation of Tables 8-10: `python exp/reconcile_tables.py`""",
              """One-key reconciliation of the scores (today's Tables 7-8): `python exp/reconcile_tables.py`""")

io.open(R, 'w', encoding='utf-8', newline='\n').write(s)
print('README updated')

C = r'D:\tmp\pvl_repo_r7\CHANGELOG.md'
c = io.open(C, encoding='utf-8').read()
entry = """## r75 - review response (definition, adjudication unit, engine stage split, release record)

* Definition 4.1 now covers support multiplicity and directly edited records, states
  that normalization state and index keys are maintained separately, and says that an
  empty verdict delta does not by itself imply an empty state update.
* Section 6.2 prices the IVM arms in absolute time (137.2 / 153.4 us against 13.7 us)
  instead of a ratio with a moving subject.
* Section 6.6 gains *Where the 401-row reversal comes from*: `exp/stage_split.py` puts
  the reversal inside the scope probe (1,566 vs 1,018 us at 401 rows, same audit INSERT,
  UPDATE and COMMIT) and shows the mask's 15.5/15.7 us floor in the replay. Table A12.
* Section 6.5 states that the emptiness certificate is claim-line level, that a
  date-of-service cap judges the day total, and that the four certified codes are
  reported at line level; `tests/test_dos_unit.py` (D1-D4) is the deterministic case set
  and writes `exp/out/dos_unit.json`.
* The 25-scope ledger is regenerated from `exp/m6_scopes.py` at this tag and reports
  20/25 for the frozen tuple against 21/25 for cutoff 0.25, 18/18 on the scored scopes,
  mean excess 1.29% / 1.34%.
* Tables A13 (per-release MUE ledger) and A14 (criterion net time by scope size) move
  from the body to `docs/appendix-A.pdf`, which keeps the body at 12 pages with
  references starting on page 13.
* `docs/RELEASE.txt` (written by `tools/release_record.py`) pins tag, commit, archive
  bytes and SHA-256, and the build command, so the PDF, the tree and the ZIP are one
  record.

"""
assert c.count('## r74') >= 1
i = c.index('## r74')
c = c[:i] + entry + c[i:]
io.open(C, 'w', encoding='utf-8', newline='\n').write(c)
print('CHANGELOG updated')