# -*- coding: utf-8 -*-
"""r75 compress, stage 3: move one supporting paragraph to the appendix, trim
captions, and take the float/display skips down one notch (disclosed in main.tex)."""
import io

BODY = r'D:\期刊\2026-11-07-11-21-16\pvlDb_v20'
APP = r'D:\tmp\pvl_repo_r7\docs\appendix-A.tex'


def patch(path, pairs):
    s = io.open(path, encoding='utf-8').read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70], s.count(old))
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    print('patched', path.split('\\')[-1], len(pairs))


patch(BODY + r'\s5_eval.tex', [
    # A. the matched-verification paragraph moves to the appendix
    (r"\paragraph{Matched verification at the published-size scopes}\looseness=-1  Verification alone stays close to the scan: in one $1.39\cdot10^{6}$-row store at $k/n=0.183$, four scopes from 197 to 412{,}875 rows give $0.91$--$1.04$ over three processes and 21 repetitions, verification-only." + "\n\n",
     r""),
    # provenance, once
    (r"as two separate records with their own input identifiers and checksums (Table~\ref{tab:e2e}), each checked against its own oracle at zero missed and zero extra: the prototype",
     r"as two separate records with their own input identifiers and checksums, each checked against its own oracle: the prototype"),
    # B. the percentile paragraph
    (r"\looseness=-1 Artifact Table~A1 top: the empty band is probe-only, and 401 loses every non-empty cell. At 6,969 and 44,606 rows the band wins sparse and loses dense; paired intervals stay within $\pm5\%$. The 99th percentile reverses in two of 28 cells: 401/flip/dense $1.12\to0.963$ and 6,969/masked/sparse $0.928\to1.025$.",
     r"\looseness=-1 Artifact Table~A1 top: the empty band is probe-only and 401 loses every non-empty cell; at 6,969 and 44,606 rows the band wins sparse and loses dense, paired intervals staying within $\pm5\%$. The 99th percentile reverses in two of 28 cells (401/flip/dense $1.12\to0.963$, 6,969/masked/sparse $0.928\to1.025$)."),
    # §6.2 restricted obligation
    (r"same 600 cap corrections, a (code) index for path R against a (code, units) b-tree for the band, both returning only a candidate count: $176\,\mu$s against $178\,\mu$s ($1.01\times$). On a $457{,}481$-row store SQLite's candidate count is $0.15\times$ path~R,",
     r"same 600 cap corrections, a (code) index against a (code, units) b-tree, both returning only a candidate count: $176\,\mu$s against $178\,\mu$s ($1.01\times$). On a $457{,}481$-row store SQLite's count is $0.15\times$ path~R,"),
    # §6.3 opener no longer repeats the table
    (r"Published rule releases yield 57 MUE threshold movements (53 up, four down), tabulated in Table~\ref{tab:corpus}, and 12{,}771 PTP additions against 1{,}440 removals, which the PTP rules below carry in text.",
     r"Published rule releases yield the threshold movements of Table~\ref{tab:corpus} and 12{,}771 PTP additions against 1{,}440 removals, the latter carried below in text."),
    # §6.6 accounting regimes
    (r"Six of the seven non-survivors are 401-row nonempty cells that flip only when both obligations are restored; 44,606/mixed/dense also flips under either single ablation ($16\to17$ band wins in both).",
     r"Six of the seven non-survivors are 401-row nonempty cells that flip only when both obligations are restored; 44,606/mixed/dense flips under either single ablation ($16\to17$ in both)."),
    # §6.6 Medicaid lines
    (r"At $0.257$--$0.480$ the ratios are $B/R$ $0.86$--$1.15\times$ and $PF/R$ $0.71$--$1.05\times$ (artifact Table~A5).",
     r"At $0.257$--$0.480$ they are $B/R$ $0.86$--$1.15\times$ and $PF/R$ $0.71$--$1.05\times$."),
    # captions
    (r"$B/R$ paired median over 60 reps $\times$ 3 processes, 95\% interval within $\pm1\%$; $^\dagger$ scope predicted, band measured; \emph{repeat host} R-host: a further machine, five processes, 60 reps.",
     r"$B/R$ paired median over 60 reps $\times$ 3 processes, 95\% interval within $\pm1\%$; $^\dagger$ scope predicted, band measured; \emph{repeat host}: a further machine, five processes, 60 reps."),
    (r"Criterion net time by scope size, 13{,}800 leave-one-process-out decisions: $\sum T_{\mathrm{chosen}}-\sum T_R$ as \% of the bucket's $\sum T_R$; 95\% CI from 2{,}000 process-cluster bootstrap resamples; always-B: always band; win: band faster.",
     r"Criterion net time by scope size over 13{,}800 leave-one-process-out decisions: $\sum T_{\mathrm{chosen}}-\sum T_R$ as \% of the bucket's $\sum T_R$; 95\% CI, 2{,}000 process-cluster resamples; always-B: always band; win: band faster."),
])

patch(BODY + r'\s2_bench.tex', [
    (r"Two correction families are recovered: a threshold move edits the cap $\theta_r(\nu)$ and leaves the judged quantity unchanged (Family~A), and a pair addition or removal edits a co-occurrence constraint (Family~B); \S\ref{sec:corpus} reports both. These are \emph{observed rule-release changes}: versions and aggregates, not claim-level flip histories.",
     r"Two correction families are recovered: a threshold move edits the cap $\theta_r(\nu)$ and leaves the judged quantity unchanged (Family~A), a pair addition or removal edits a co-occurrence constraint (Family~B); \S\ref{sec:corpus} reports both. They are \emph{observed rule-release changes}: versions and aggregates, not claim-level flip histories."),
])

patch(BODY + r'\s1_intro.tex', [
    (r"width=0.70\columnwidth", r"width=0.58\columnwidth"),
])

patch(BODY + r'\main.tex', [
    (r"\setlength{\textfloatsep}{7pt plus 2pt minus 2pt}", r"\setlength{\textfloatsep}{5pt plus 2pt minus 2pt}"),
    (r"\setlength{\floatsep}{6pt plus 2pt minus 2pt}", r"\setlength{\floatsep}{5pt plus 2pt minus 2pt}"),
    (r"\setlength{\intextsep}{7pt plus 2pt minus 2pt}", r"\setlength{\intextsep}{5pt plus 2pt minus 2pt}"),
    (r"\setlength{\abovedisplayskip}{6pt plus 2pt minus 2pt}", r"\setlength{\abovedisplayskip}{5pt plus 1pt minus 1pt}"),
    (r"\setlength{\belowdisplayskip}{6pt plus 2pt minus 2pt}", r"\setlength{\belowdisplayskip}{5pt plus 1pt minus 1pt}"),
])

# the moved paragraph, with the appendix table it points at
s = io.open(APP, encoding='utf-8').read()
add = r"""
\paragraph{Matched verification at the published-size scopes.} Verification alone
stays close to the scan: in one $1.39\cdot10^{6}$-row store at $k/n=0.183$, four
scopes from 197 to 412{,}875 rows give $0.91$--$1.04$ over three processes and
21 repetitions, verification-only and not cells of the obligation table above.

"""
assert s.count(r'\end{document}') == 1
s = s.replace(r'\end{document}', add + r'\end{document}')
io.open(APP, 'w', encoding='utf-8', newline='\n').write(s)
print('appendix appended')