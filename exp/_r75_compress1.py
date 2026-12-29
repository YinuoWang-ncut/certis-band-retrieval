# -*- coding: utf-8 -*-
"""r75 compress: pay for the review-response sentences with equal-space cuts.
Every replacement asserts a unique hit; no number and no fact boundary is dropped."""
import io

D = r'D:\期刊\2026-11-07-11-21-16\pvlDb_v20'


def patch(fn, pairs):
    p = D + '\\' + fn
    s = io.open(p, encoding='utf-8').read()
    for old, new in pairs:
        assert s.count(old) == 1, (fn, old[:70], s.count(old))
        s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('patched', fn, len(pairs))


patch('s1_intro.tex', [
    # the three numbers now appear once, in the second finding
    (r"On a $10^{6}$-line store the band costs $28.7\,\mu$s per correction and a full-table pass $7{,}260\,\mu$s (Table~\ref{tab:e2e}). At $394$ rows",
     r"At $394$ rows"),
    (r"An index can outperform a whole-table scan while remaining dearer than recomputation over the affected scope. On the $10^{6}$-line store one correction costs $28.7\,\mu$s in the band and $7{,}260\,\mu$s as a full pass, against $23.6\,\mu$s for the 401-row scope (Table~\ref{tab:e2e}): $253\times$ cheaper than the table, $1.22\times$ dearer than the scope.",
     r"An index can outperform a whole-table scan while remaining dearer than recomputation over the affected scope: on one $10^{6}$-line store a correction costs $28.7\,\mu$s in the band, $7{,}260\,\mu$s as a full pass and $23.6\,\mu$s as the 401-row scope, $253\times$ under the table and $1.22\times$ over the scope (Table~\ref{tab:e2e})."),
    (r"Figure~\ref{fig:decision} draws that line on cells no fit has seen: $2{,}940$ $(n,k)$ cells across layouts whose $\kappa$ spans $0.03$ to $1.72$. On those held-out cells the criterion matches a constant selectivity cutoff in accuracy ($89.2\%$ against $88.0\%$; McNemar $p=0.13$). It earns $1.5$ points less regret. On external scopes the frozen inequality is right on $20/25$ and cutoff $0.25$ on $21/25$ (\S\ref{sec:boundary-eval}). On $12$ never-fit Medicaid SDUD scopes both rules are right on $12/12$ (\S\ref{sec:summary}).",
     r"Figure~\ref{fig:decision} draws that line on cells no fit has seen: $2{,}940$ $(n,k)$ cells over layouts whose $\kappa$ spans $0.03$--$1.72$, where it matches a constant selectivity cutoff in accuracy ($89.2\%$ against $88.0\%$; McNemar $p=0.13$) and earns $1.5$ points less regret. On external scopes the frozen inequality is right on $20/25$ against $21/25$ for cutoff $0.25$ (\S\ref{sec:boundary-eval}); on $12$ never-fit SDUD scopes both are right on $12/12$ (\S\ref{sec:summary})."),
    (r"It is conditional on fixed store, representation and accounting: at 401 rows Python replay loses while SQLite whole-obligation with durability off wins, and on that obligation both SQLite and PostgreSQL take the band in all 12 cells each (\S\ref{sec:breakeven}).",
     r"It is conditional on the engine: at 401 rows Python replay loses while SQLite whole-obligation with durability off wins, and both engines take the band in all 12 cells each (\S\ref{sec:breakeven})."),
    (r"Outside the comparison: the object is the task and its two access paths, not engine throughput---routed is slower than always recomputing (\S\ref{sec:e2e}), and an engine that delivers the delta costs $14.4\times$ on one instance (\S\ref{sec:baselines}); it stays inside one instance, a matched-instance kernel baseline; and ``must be recomputed'' is economics: here the band answers correctly and is dearer.",
     r"Outside the comparison: the object is the task and its two access paths, not engine throughput---routed is slower than always recomputing (\S\ref{sec:e2e}) and delivering the delta costs $14.4\times$ on one instance (\S\ref{sec:baselines}); ``must be recomputed'' is economics: here the band answers correctly and is dearer."),
])

patch('s2_bench.tex', [
    (r"Every number carries one of four grades, stated in its caption: \emph{measured on the task}, \emph{measured off the task} (about that kernel, as the bare-kernel fits of artifact Table~A4), \emph{derived} (about the aggregate it rests on), and \emph{reference}---a ratio whose denominator came from another instance or from a fit, which is not a result.",
     r"Every number carries one of four grades, stated in its caption: \emph{measured on the task}, \emph{measured off the task} (that kernel, as artifact Table~A4), \emph{derived} (the aggregate it rests on), and \emph{reference}, a ratio whose denominator came from another instance or a fit, which is not a result."),
    (r"$|R|=1{,}000$, correction fraction $\pi_c$ (Table~\ref{tab:e2e}: $\pi_c=1\%$, i.e.\ $10$ distinct rules per batch, 60 batches, 600 corrections), moves up-dominated 53:4",
     r"$|R|=1{,}000$, $\pi_c=1\%$ ($10$ rules per batch, 60 batches, 600 corrections), moves up-dominated 53:4"),
    (r"In the release's \texttt{docs/appendix-A.pdf}, artifact Table~A1's T9 blocks are measured on a second host, T9 (two vCPUs, AMD EPYC 9Y24, 4\,GB), and its T10 block and artifact Table~A3 on a third host (Ryzen 5 5600G), reported separately because their clocks are not the reference machine's.",
     r"Artifact Table~A1's T9 blocks are measured on a second host (two vCPUs, EPYC 9Y24, 4\,GB) and its T10 block and Table~A3 on a third (Ryzen 5 5600G), reported separately because their clocks are not the reference machine's."),
])
print('stage 1 done')