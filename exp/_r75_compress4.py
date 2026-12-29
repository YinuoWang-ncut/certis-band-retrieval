# -*- coding: utf-8 -*-
"""r75 compress, stage 4: two summary tables move to the artifact appendix
(corpus ledger, bucket ledger) and the body references them by A-number."""
import io

BODY = r'D:\期刊\2026-11-07-11-21-16\pvlDb_v20'
APP = r'D:\tmp\pvl_repo_r7\docs\appendix-A.tex'

corpus_block = r"""\begin{table}[t]
\caption{{\normalfont\textit{(measured on the task)}} Family A (MUE) as published; PTP deltas in text. diff/new/gone: over six releases (2025 Q1, Q4, 2026 Q1--Q4; 15{,}212 codes in Q4), successive releases, not adjacent seasons.}
\label{tab:corpus}
\centering
\scriptsize
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrrrr@{}}
\toprule
\textbf{transition} & \textbf{new} & \textbf{gone} & \textbf{threshold} & \textbf{up} & \textbf{down} & \textbf{MAI} \\
\midrule
2025Q1$\to$2025Q4 & 224 & 53 & 17 & 14 & 3 & 8 \\
2025Q4$\to$2026Q1 & 187 & 84 & 2  & 2  & 0 & 1 \\
2026Q1$\to$2026Q2 & 120 & 85 & 6  & 5  & 1 & 1 \\
2026Q2$\to$2026Q3 & 74  & 7  & 1  & 1  & 0 & 0 \\
2026Q3$\to$2026Q4 & 51  & 1  & 31 & 31 & 0 & 0 \\
\bottomrule
\end{tabular}
\end{table}
"""

tail_block = r"""\begin{table}[t]
\caption{{\normalfont\textit{(measured; derived)}} Criterion net time by scope size over 13{,}800 leave-one-process-out decisions: $\sum T_{\mathrm{chosen}}-\sum T_R$ as \% of the bucket's $\sum T_R$; 95\% CI, 2{,}000 process-cluster resamples; always-B: always band; win: band faster.}
\label{tab:tail}
\centering
\tiny
\setlength{\tabcolsep}{1.6pt}
\begin{tabular}{@{}lrrrrr@{}}
\toprule
$n$ bucket & dec. & \%~$\sum T_R$ & crit.\ net [95\% CI] & always-B & win \\
\midrule
$<594$            & 9{,}223 & 43.1 & $0.00$\%                  & $+31.8$\% & 6.2\% \\
594--1{,}005      & 667     & 4.3  & $+4.58$\% [3.9, 5.3]      & $+18.1$\% & 18.3\% \\
1{,}005--2{,}000  & 138     & 0.8  & $+14.26$\% [12.9, 15.6]   & $+13.9$\% & 12.3\% \\
$\ge$2{,}000      & 3{,}772 & 51.9 & $+0.23$\% [$-0.15$, 0.61] & $+18.5$\% & 33.1\% \\
\bottomrule
\end{tabular}
\end{table}
"""

app13 = r"""\begin{table}[h]
\caption{(measured on the task) Family A (MUE) as published, moved out of the main text: diff/new/gone over six releases (2025 Q1, Q4, 2026 Q1--Q4; 15{,}212 codes in Q4), successive releases, not adjacent seasons. PTP deltas are in the main text.}
\label{tab:A13}
\centering
\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrrrrrr@{}}
\toprule
\textbf{transition} & \textbf{new} & \textbf{gone} & \textbf{threshold} & \textbf{up} & \textbf{down} & \textbf{MAI} \\
\midrule
2025Q1$\to$2025Q4 & 224 & 53 & 17 & 14 & 3 & 8 \\
2025Q4$\to$2026Q1 & 187 & 84 & 2  & 2  & 0 & 1 \\
2026Q1$\to$2026Q2 & 120 & 85 & 6  & 5  & 1 & 1 \\
2026Q2$\to$2026Q3 & 74  & 7  & 1  & 1  & 0 & 0 \\
2026Q3$\to$2026Q4 & 51  & 1  & 31 & 31 & 0 & 0 \\
\bottomrule
\end{tabular}
\end{table}

\begin{table}[h]
\caption{(measured; derived) Criterion net time by scope size over 13{,}800 leave-one-process-out decisions, moved out of the main text: $\sum T_{\mathrm{chosen}}-\sum T_R$ as \% of the bucket's $\sum T_R$; 95\% CI, 2{,}000 process-cluster resamples; always-B: always band; win: band faster.}
\label{tab:A14}
\centering
\small
\setlength{\tabcolsep}{3pt}
\begin{tabular}{@{}lrrrrr@{}}
\toprule
$n$ bucket & dec. & \%~$\sum T_R$ & crit.\ net [95\% CI] & always-B & win \\
\midrule
$<594$            & 9{,}223 & 43.1 & $0.00$\%                  & $+31.8$\% & 6.2\% \\
594--1{,}005      & 667     & 4.3  & $+4.58$\% [3.9, 5.3]      & $+18.1$\% & 18.3\% \\
1{,}005--2{,}000  & 138     & 0.8  & $+14.26$\% [12.9, 15.6]   & $+13.9$\% & 12.3\% \\
$\ge$2{,}000      & 3{,}772 & 51.9 & $+0.23$\% [$-0.15$, 0.61] & $+18.5$\% & 33.1\% \\
\bottomrule
\end{tabular}
\end{table}

"""

p = BODY + r'\s5_eval.tex'
s = io.open(p, encoding='utf-8').read()
assert s.count(corpus_block) == 1 and s.count(tail_block) == 1
s = s.replace(corpus_block, '').replace(tail_block, '')
pairs = [
    (r"Published rule releases yield the threshold movements of Table~\ref{tab:corpus} and 12{,}771 PTP additions",
     r"Published rule releases yield the threshold movements of artifact Table~A13 and 12{,}771 PTP additions"),
    (r"leave-one-process-out misroutes cost $5.6\%$ of summed recompute (Table~\ref{tab:tail}).",
     r"leave-one-process-out misroutes cost $5.6\%$ of summed recompute (artifact Table~A14)."),
    (r"Bucketed by $n$ (Table~\ref{tab:tail}), the excess is zero below 594 rows",
     r"Bucketed by $n$ (artifact Table~A14), the excess is zero below 594 rows"),
    # trim two long paragraphs while the tables move
    (r"The scope-level bootstrap gives $-16$ to $+8$ points on accuracy and $-1.5$ to $+1.9\%$ on regret; over $11$ programme/NDC clusters, $-16$ to $+11$ points and $-1.4$ to $+2.3\%$ on regret. In the 1{,}005--2{,}000 bucket the arms sit within $0.4$ points; over all buckets always-B pays $29.31\%$ against $5.57\%$ (Table~\ref{tab:baselines}).",
     r"The scope-level bootstrap gives $-16$ to $+8$ points on accuracy and $-1.5$ to $+1.9\%$ on regret; over $11$ programme/NDC clusters, $-16$ to $+11$ and $-1.4$ to $+2.3\%$. Over all buckets always-B pays $29.31\%$ against $5.57\%$ (Table~\ref{tab:baselines})."),
    (r"The four DME scopes are an in-sample illustration: three of them (A6534, A6533, A6530) gave the earlier DME tuple ($\kappa=0.110$, $\Delta p=221$), right on $17$ SDUD scopes. On $12$ further SDUD scopes from three NDCs held out from every fit, frozen tuple and cutoff $0.25$ are both right on $12/12$. Mean excess there is $0.00\%$, at densities up to $0.21$, with one interval spanning 1.",
     r"The four DME scopes are in-sample: three (A6534, A6533, A6530) gave the earlier DME tuple ($\kappa=0.110$, $\Delta p=221$), right on $17$ SDUD scopes. On $12$ further SDUD scopes from three NDCs held out from every fit both rules are right on $12/12$, mean excess $0.00\%$ at densities up to $0.21$, one interval spanning 1."),
    (r"A pre-timing check asserts all four arms emit the same net delta and support; timed arms run in random order---R, fixed B (probe in its clock), PF, VF---write-back charged to both. The dense cells are host-specific: a repeat host retimes them above $1$ (Table~\ref{tab:six}) and each host refits $(\kappa,\Delta p)$; the all-six result is a replay-host conclusion. Artifact Table~A1 top adds the empty band and the 401-, 6{,}969- and 44{,}606-row sizes.",
     r"A pre-timing check asserts all four arms emit the same net delta and support; timed arms run in random order (R, fixed B with the probe in its clock, PF, VF), write-back charged to both. The dense cells are host-specific: a repeat host retimes them above $1$ (Table~\ref{tab:six}) and each host refits $(\kappa,\Delta p)$, so all six is a replay-host conclusion; artifact Table~A1 top adds the empty band and the 401-, 6{,}969- and 44{,}606-row sizes."),
]
for old, new in pairs:
    assert s.count(old) == 1, (old[:60], s.count(old))
    s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('body patched')

a = io.open(APP, encoding='utf-8').read()
assert a.count(r'\end{document}') == 1
a = a.replace(r'\end{document}', app13 + r'\end{document}')
io.open(APP, 'w', encoding='utf-8', newline='\n').write(a)
print('appendix tables added')

i = BODY + r'\s1_intro.tex'
t = io.open(i, encoding='utf-8').read()
assert t.count(r'width=0.58\columnwidth') == 1
t = t.replace(r'width=0.58\columnwidth', r'width=0.50\columnwidth')
io.open(i, 'w', encoding='utf-8', newline='\n').write(t)
print('figure narrowed')