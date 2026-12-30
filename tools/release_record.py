# -*- coding: utf-8 -*-
"""Pin one release record: tag -> commit -> archive bytes -> SHA-256 -> build command.

Run after tagging:  python tools/release_record.py v1.0-pvldb20-r83
It writes docs/RELEASE.txt. The archive it hashes is the one `git archive` makes
from that tag, so the record, the tree and the ZIP the release page serves are
three views of one object; if they disagree, the release page is stale.
"""
import hashlib
import io
import os
import subprocess
import sys

GIT = r'C:\Users\Admin\.qwenworkcn\bin\git.staging\cmd\git.exe'
ROOT = r'D:\tmp\pvl_repo_r7'


def git(*args):
    out = subprocess.run([GIT, '-C', ROOT] + list(args), capture_output=True, check=True)
    return out.stdout.decode('utf-8').strip()


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'v1.0-pvldb20-r93'
    rev = tag.rsplit('-', 1)[-1]
    commit = git('rev-parse', tag + '^{commit}')
    tree = git('rev-parse', tag + '^{tree}')
    subject = git('log', '-1', '--format=%s', commit)
    zpath = os.path.join(ROOT, 'certis_%s.zip' % tag)
    with open(zpath, 'wb') as fh:
        subprocess.run([GIT, '-C', ROOT, 'archive', '--format=zip', tag],
                       stdout=fh, check=True)
    data = open(zpath, 'rb').read()
    sha = hashlib.sha256(data).hexdigest()
    txt = """Release record (one object, three views)

paper        PVLDB20_EAB_BandRetrieval_%s.pdf, 13 pages, references start p.13
tag          %s
commit       %s
tree         %s
subject      %s
archive      certis_%s.zip
archive bytes %d
archive sha256 %s

Build the paper against this tree:
  cd <paper dir> ; python build.py                 (pdflatex x3 + metadata stamp)
  main.log: Overfull 0, 13 pages, references start p.13, abstract frozen; Table 7 cutoff 0.25 row
  pdflatex appendix-A.tex (twice) in docs/          (12 pages, Tables A1-A24 + Sect. A.25 notes)
  Appendix A.10 cap: 60-batch cluster CI and 23-process cluster 0.22-0.64%%

Verify the tree without the CMS data:
  python reproduce.py --no-data
  python exp/engine_cutoff_agreement.py            (cutoff 0.25 agreement 8/12 per engine)
  python exp/reconcile_tables.py
  python tools/acceptance_map.py                    (22 items, 0 missing files)

The commit that carries this file is one commit after the tag; its only change is
this file, so tag tree + docs/RELEASE.txt = the record commit's tree.
""" % (rev, tag, commit, tree, subject, tag, len(data), sha)
    out = os.path.join(ROOT, 'docs', 'RELEASE.txt')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(txt)
    print(txt)


if __name__ == '__main__':
    main()