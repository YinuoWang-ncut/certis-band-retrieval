# -*- coding: utf-8 -*-
"""r75 compress, stage 2: §6 and its captions."""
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


patch('s5_eval.tex', [
    # held-out cells
    (r"four scopes from 197 to 412{,}875 rows give $0.91$--$1.04$ over three processes and 21 repetitions---verification-only, not cells of \S\ref{sec:breakeven}.",
     r"four scopes from 197 to 412{,}875 rows give $0.91$--$1.04$ over three processes and 21 repetitions, verification-only."),
    # IVM, absolute times
    (r"On this instance that step takes $137.2\,\mu$s against $13.7\,\mu$s for the band followed by masking ($10.0\times$), and $153.4\,\mu$s to certify emptiness ($11.2\times$). A second machine agrees.",
     r"That step takes $137.2\,\mu$s here, against $13.7\,\mu$s for the band followed by masking ($10.0\times$) and $153.4\,\mu$s to certify emptiness ($11.2\times$); a second machine agrees."),
    # §6.4 opener
    (r"One inequality, \eqref{eq:criterion}, matches the stopwatch on $89.2\%$ of $2{,}940$ held-out cells and on $82.3\%$ over $13{,}800$ replay decisions, the same $82.3\%$ when each of the 23 processes is scored by the tuple fitted on the other 22 (Table~\ref{tab:baselines}); one number, $n_0=594$ rows, places the crossing.",
     r"One inequality, \eqref{eq:criterion}, matches the stopwatch on $89.2\%$ of $2{,}940$ held-out cells and on $82.3\%$ of $13{,}800$ replay decisions, unchanged when each of the 23 processes is scored by the tuple fitted on the other 22 (Table~\ref{tab:baselines}); one number, $n_0=594$ rows, places the crossing."),
    # probe accounting
    (r"\paragraph{Three comparisons, and where the probe sits} The probe must be charged once, and where decides which inequality applies: a comparison starting after the rank probe measures the cheaper arm conditional on paid discovery; one against unprobed recomputation charges it on both branches.",
     r"\paragraph{Three comparisons, and where the probe sits} The probe is charged once, and where decides which inequality applies: after it, a comparison measures the cheaper arm conditional on paid discovery; against unprobed recomputation it is charged on both branches."),
    # duplicate oracle regret
    (r"Oracle regret is $5.57\%$ against $5.15\%$ (Tables~A8--A10).",
     r"Per-bucket splits are in Tables~A8--A10."),
    # the boundary diagnostic paragraph
    (r"Across the $13{,}800$ leave-one-process-out decisions it agrees with the measured winner on $82.3\%$ against $85.8\%$ for always-scope, and its excess over the per-correction oracle is $5.57\%$ of $\sum T_R$ against $5.15\%$. It explains the measured break-even boundary; as a default routing policy for these traces it does not beat always-scope.",
     r"Across the $13{,}800$ leave-one-process-out decisions it agrees with the measured winner on $82.3\%$ against $85.8\%$ for always-scope, and its excess over the per-correction oracle is $5.57\%$ of $\sum T_R$ against $5.15\%$. It explains the measured break-even boundary; as a default routing policy it does not beat always-scope."),
    # 25 external scopes
    (r"Table~\ref{tab:extscopes} scores every scope under one frozen tuple (Table~\ref{tab:tuples}, record 2) and one cutoff. Mean excess is $1.29\%$ for the tuple against $1.34\%$ for cutoff $0.25$, and the difference interval spans zero (Table~\ref{tab:extscopes}). Over the $25$ scopes the scope-level bootstrap gives $-16$ to $+8$ points on accuracy. On regret its interval is $-1.5$ to $+1.9\%$. Over $11$ programme/NDC clusters the cluster bootstrap gives $-16$ to $+11$ points. On regret its interval is $-1.4$ to $+2.3\%$. In the 1{,}005--2{,}000 bucket the two arms sit within $0.4$ points of each other; over all buckets always-B pays $29.31\%$ against $5.57\%$ (Table~\ref{tab:baselines}). On the $20$ scopes whose interval excludes 1, both rules are right on $18$. Five that span 1 (A6530 and four SDUD cells, ledger in artifact Table~A11) are marked $^{\dagger}$ and not scored, their point estimates favouring the cutoff on three and the tuple on two (overall $20/25$ against $21/25$).",
     r"Table~\ref{tab:extscopes} scores every scope under one frozen tuple (Table~\ref{tab:tuples}, record 2) and one cutoff. Mean excess is $1.29\%$ against $1.34\%$ for cutoff $0.25$, and the difference interval spans zero. The scope-level bootstrap gives $-16$ to $+8$ points on accuracy and $-1.5$ to $+1.9\%$ on regret; over $11$ programme/NDC clusters, $-16$ to $+11$ points and $-1.4$ to $+2.3\%$ on regret. In the 1{,}005--2{,}000 bucket the arms sit within $0.4$ points; over all buckets always-B pays $29.31\%$ against $5.57\%$ (Table~\ref{tab:baselines}). Both rules are right on $18$ of the $20$ scopes whose interval excludes 1; the five that span 1 (A6530 and four SDUD cells, artifact Table~A11) are marked $^{\dagger}$ and not scored, their point estimates favouring the cutoff on three and the tuple on two ($20/25$ against $21/25$)."),
    (r"The SDUD rows are reconstructed from published NDC totals, so they test transfer across scope size and density, not per-claim adjudication. Leave-one-cluster-out gives $18/20$ for each.",
     r"The SDUD rows are reconstructed from published NDC totals, so they test transfer across size and density, not per-claim adjudication; leave-one-cluster-out gives $18/20$ for each."),
    # §6.5 line-level certificate
    (r"The certificate is a claim-line statement, with $B$ beneficiary-days bounding the largest \emph{line} by $S-B+1$. A date-of-service cap (MAI 2/3) judges the units summed over one service day, where two one-unit lines leave the line band empty while the day total lies in it; per-code MAI is part of the release and not an input of the certificate, so the four certified codes are reported at line level (tests/test\_dos\_unit.py, cases D1--D4).",
     r"The certificate is a claim-line statement: $B$ beneficiary-days bound the largest \emph{line} by $S-B+1$. A date-of-service cap (MAI 2/3) judges the units summed over one service day, where two one-unit lines leave the line band empty while the day total lies in it; per-code MAI is not an input of the certificate, so the four certified codes are reported at line level (\texttt{tests/test\_dos\_unit.py}, D1--D4)."),
    # §6.6 percentiles
    (r"The 99th percentile reverses in two of 28 cells. One is 401/flip/dense, $1.12\to0.963$. The other is 6,969/masked/sparse, $0.928\to1.025$.",
     r"The 99th percentile reverses in two of 28 cells: 401/flip/dense $1.12\to0.963$ and 6,969/masked/sparse $0.928\to1.025$."),
    # §6.6 engine paragraph
    (r"The 401-row cell is T9's (NumPy); engine cells are band-cheaper because $F_R$ is $0.7$--$1.9$\,ms against $12.2\,\mu$s on T9 (artifact Table~A3).",
     r"$F_R$ per engine is $0.7$--$1.9$\,ms against $12.2\,\mu$s on T9 (artifact Table~A3)."),
    (r"Engine costs move the crossing left: the frozen tuple predicts 6/12 per engine, all misses S-predicted. A SQLite refit gives $\kappa'=0.41$, $\Delta p'=4{,}554$. A PostgreSQL refit gives $0.15$ and $266$. The refits agree on $5/12$ and $6/12$ cells.",
     r"Engine costs move the crossing left: the frozen tuple predicts 6/12 per engine, all misses S-predicted; SQLite refits to $\kappa'=0.41$, $\Delta p'=4{,}554$ and PostgreSQL to $0.15$, $266$, agreeing with the tuple on $5/12$ and $6/12$ cells."),
    # §6.6 stage split
    (r"\paragraph{Where the 401-row reversal comes from} Stage clocks inside the engine put it in discovery. The two arms share the audit INSERT, the UPDATE and the COMMIT, and differ only in the access path: SEARCH \texttt{r\_claims} USING INDEX \texttt{idx\_code} against SEARCH \texttt{b\_claims} USING INDEX \texttt{idx\_band}. At 401 rows the scope probe returns 401 rows and costs 1{,}566\,$\mu$s; the band probe returns none and costs 1{,}018 (artifact Table~A12). In the replay the mask costs 15.5\,$\mu$s on 161 candidates and 15.7 on 401 rows, a per-correction floor the candidate count does not move, so the 2.6\,$\mu$s probe buys no saving; only at $k=165{,}563$ does the scatter fall below the sequential pass. The crossing is a property of the mask's granularity and of the access path, not of 401 rows.",
     r"\paragraph{Where the 401-row reversal comes from} Stage clocks inside the engine put it in discovery: the arms share the audit INSERT, the UPDATE and the COMMIT and differ only in the access path (SEARCH \texttt{r\_claims} USING INDEX \texttt{idx\_code} against SEARCH \texttt{b\_claims} USING INDEX \texttt{idx\_band}). At 401 rows the scope probe returns 401 rows in 1{,}566\,$\mu$s, the band probe none in 1{,}018 (artifact Table~A12). In the replay the mask costs 15.5\,$\mu$s on 161 candidates and 15.7 on 401 rows, a per-correction floor the candidate count does not move, so the 2.6\,$\mu$s probe buys no saving; only at $k=165{,}563$ does the scatter fall below the sequential pass. The crossing is a property of the mask's granularity and of the access path, not of 401 rows."),
    # §6.6 closed loop
    (r"At zero edits VF ties R (paired median $0.992$, 95\% CI $0.975$--$1.017$). At that rate PF costs $1.033\times$ and B $1.112\times$. At $1.4\%$ value edits VF costs $1.059\times$. PF costs $1.111\times$ and B $1.174\times$. At $11.1\%$ value edits VF costs $1.842\times$. PF costs $1.859\times$ and B $2.010\times$.",
     r"At zero edits VF ties R (paired median $0.992$, 95\% CI $0.975$--$1.017$), PF costs $1.033\times$ and B $1.112\times$; at $1.4\%$ value edits VF costs $1.059\times$, PF $1.111\times$, B $1.174\times$; at $11.1\%$, VF $1.842\times$, PF $1.859\times$, B $2.010\times$."),
    # captions
    (r"flips 42{,}116 archived / 42{,}111 rerun, two records each against its own oracle (0 missed, 0 extra): \texttt{w12\_results.json} sha256 \texttt{9abd1e06}, \texttt{tab2\_main.json} sha256 \texttt{53e41a6f}.",
     r"flips 42{,}116 archived / 42{,}111 rerun, two records each against its own oracle (0 missed, 0 extra); sha256 \texttt{9abd1e06} and \texttt{53e41a6f}."),
    (r"$n$ scope rows, $k/n$ band density, $B/R$ measured band-to-scope ratio with 95\% interval (3-process range for DME, shape envelope over the three timings of a density for SDUD); $^{\dagger}$ interval spans 1, not scored and not a tie; crit, cut: frozen tuple (Table~\ref{tab:tuples}, record 2) and cutoff $k/n<0.25$ against the measured winner ($\checkmark$ right, $\times$ wrong, $^{\dagger}$ interval spans 1, not scored). \texttt{exp/m6\_scopes.py} at tag \texttt{v1.0-pvldb20-r74} $\to$ \texttt{exp/out/m6\_scopes.json}.",
     r"$n$ scope rows, $k/n$ density, $B/R$ band-to-scope ratio with the interval as printed (3-process range for DME, shape envelope over the three timings of a density for SDUD; two estimators, and touching 1 is not a tie); $^{\dagger}$ not scored. crit, cut: frozen tuple (Table~\ref{tab:tuples}, record 2) and cutoff $k/n<0.25$ against the measured winner ($\checkmark$ right, $\times$ wrong, $^{\dagger}$ not scored). \texttt{exp/m6\_scopes.py} at tag \texttt{v1.0-pvldb20-r75} $\to$ \texttt{exp/out/m6\_scopes.json}."),
])
print('stage 2 done')