# -*- coding: utf-8 -*-
"""r75: manuscript edits for the r73/74 review (definition, absolute times,
provenance, adjudication unit, boundary paragraph, front-page lead, stage split).
Every replacement asserts a unique hit."""
import io

D = r'D:\期刊\2026-11-07-11-21-16\pvlDb_v20'


def patch(fn, pairs):
    p = D + '\\' + fn
    s = io.open(p, encoding='utf-8').read()
    for old, new in pairs:
        assert s.count(old) == 1, (fn, old[:60], s.count(old))
        s = s.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('patched', fn, len(pairs))


# 1. Definition 4.1: support multiplicity, edited records, state vs verdict
patch('s3_boundary.tex', [(
    r"For a correction $c$, let $S_c$ be a \emph{candidate-complete recomputation scope}: every record whose verdict may change is contained in $S_c$. A parameter-only correction with unchanged eligibility uses the affected applicability scope; a correction changing group membership or dependencies uses the union of the affected old and new scopes, together with the directly edited record identifiers.",
    r"For a correction $c$, let $S_c$ be a \emph{candidate-complete recomputation scope}: every record whose verdict \emph{or support multiplicity} may change is contained in $S_c$, together with the directly edited record identifiers. A parameter-only correction with unchanged eligibility uses the affected applicability scope; a correction changing group membership or dependencies uses the union of the affected old and new scopes. Normalization state and index keys are maintained where required, separately from $S_c$: an empty verdict delta does not by itself imply an empty state update.",
)])

# 2. Section 6.2: absolute times, explicit subject
patch('s5_eval.tex', [(
    r"maintains the view: rebuilding after a moved rule (1.49\,s) is separate from the incremental step, which delivers the band's claim set; against the band's $13.7\,\mu$s it is $10.0\times$ cheaper asked \emph{which} verdicts change, $11.2\times$ asked only \emph{whether any} does. A second machine agrees.",
    r"maintains the view: rebuilding after a moved rule (1.49\,s) is separate from the incremental step, which delivers the band's claim set. On this instance that step takes $137.2\,\mu$s against $13.7\,\mu$s for the band followed by masking ($10.0\times$), and $153.4\,\mu$s to certify emptiness ($11.2\times$). A second machine agrees.",
)])

# 3. Table 4 body: two records, two oracles
patch('s5_eval.tex', [(
    r"An independent rerun gives 42{,}111 against 42{,}116 archived: the prototype took its pair order from a Python set, so the count moved with the hash seed ($42{,}098$--$42{,}130$ over four seeds); the shipped tree sorts $(x,y)$ keys and returns 42{,}111 in every process, no invariant moving.",
    r"An independent rerun gives 42{,}111 against 42{,}116 archived, as two separate records with their own input identifiers and checksums (Table~\ref{tab:e2e}), each checked against its own oracle at zero missed and zero extra: the prototype took its pair order from a Python set, so the count moved with the hash seed ($42{,}098$--$42{,}130$ over four seeds); the shipped tree sorts $(x,y)$ keys and returns 42{,}111 in every process, no invariant moving.",
)])

# 4. Table 4 caption: provenance
patch('s5_eval.tex', [(
    r"flips 42{,}116 archived / 42{,}111 rerun.",
    r"flips 42{,}116 archived / 42{,}111 rerun, two records each against its own oracle (0 missed, 0 extra): \texttt{w12\_results.json} sha256 \texttt{9abd1e06}, \texttt{tab2\_main.json} sha256 \texttt{53e41a6f}.",
)])

# 5. Section 6.4: boundary diagnostic paragraph, replacing the duplicate sentence
patch('s5_eval.tex', [(
    r"Always-scope remains the stronger default, and the criterion is a boundary and planning diagnostic.",
    r"",
), (
    r"\paragraph{Held-out cells of one generator}",
    r"\paragraph{A boundary and a planning diagnostic, not a router} The fitted criterion describes where band retrieval pays off; it does not improve on always recomputing the affected scope on these traces. Across the $13{,}800$ leave-one-process-out decisions it agrees with the measured winner on $82.3\%$ against $85.8\%$ for always-scope, and its excess over the per-correction oracle is $5.57\%$ of $\sum T_R$ against $5.15\%$. It explains the measured break-even boundary; as a default routing policy for these traces it does not beat always-scope.\looseness=-2" + "\n\n" + r"\paragraph{Held-out cells of one generator}",
)])

# 6. Table 10 caption: intervals are not one thing, spans 1 is not a tie, tag
patch('s5_eval.tex', [(
    r"$^{\dagger}$ interval spans 1 (tie); crit, cut:",
    r"$^{\dagger}$ interval spans 1, not scored and not a tie; crit, cut:",
), (
    r"\texttt{exp/out/m6\_scopes.json}.}",
    r"\texttt{exp/m6\_scopes.py} at tag \texttt{v1.0-pvldb20-r74} $\to$ \texttt{exp/out/m6\_scopes.json}.}",
)])

# 7. Section 6.5: SDUD rows are reconstructed, not claim records
patch('s5_eval.tex', [(
    r"A grid-search refit on a dev/test split (artifact Table~A7) and cutoff $0.25$ are each right on $9$ of $10$ decisive test scopes.",
    r"A grid-search refit on a dev/test split (artifact Table~A7) and cutoff $0.25$ are each right on $9$ of $10$ decisive test scopes. The SDUD rows are reconstructed from published NDC totals, so they test transfer across scope size and density, not per-claim adjudication.",
)])

# 8. Section 6.5: the judged quantity is a claim line
patch('s5_eval.tex', [(
    r"DME Supplier Services over 2024 Q1--2026 Q4 adds 32 edits: one certificate (A7021: 35 services in 35 claims, $S-B+1=1<2$), 9 undecided, 4 inside, 18 unobserved.",
    r"DME Supplier Services over 2024 Q1--2026 Q4 adds 32 edits: one certificate (A7021: 35 services in 35 claims, $S-B+1=1<2$), 9 undecided, 4 inside, 18 unobserved. The certificate is a claim-line statement, with $B$ beneficiary-days bounding the largest \emph{line} by $S-B+1$. A date-of-service cap (MAI 2/3) judges the units summed over one service day, where two one-unit lines leave the line band empty while the day total lies in it; per-code MAI is part of the release and not an input of the certificate, so the four certified codes are reported at line level (tests/test\_dos\_unit.py, cases D1--D4).",
)])

# 9. Section 1.2: lead with the three numbers
patch('s1_intro.tex', [(
    r"An index can outperform a whole-table scan while remaining dearer than recomputation over the affected scope.",
    r"An index can outperform a whole-table scan while remaining dearer than recomputation over the affected scope. On the $10^{6}$-line store one correction costs $28.7\,\mu$s in the band and $7{,}260\,\mu$s as a full pass, against $23.6\,\mu$s for the 401-row scope (Table~\ref{tab:e2e}): $253\times$ cheaper than the table, $1.22\times$ dearer than the scope.",
)])

# 10. Section 6.6: stage split, where the reversal comes from
patch('s5_eval.tex', [(
    r"\paragraph{The closed loop: one correction sequence, one maintainable index}",
    r"\paragraph{Where the 401-row reversal comes from} Stage clocks inside the engine put it in discovery. The two arms share the audit INSERT, the UPDATE and the COMMIT, and differ only in the access path: SEARCH \texttt{r\_claims} USING INDEX \texttt{idx\_code} against SEARCH \texttt{b\_claims} USING INDEX \texttt{idx\_band}. At 401 rows the scope probe returns 401 rows and costs 1{,}566\,$\mu$s; the band probe returns none and costs 1{,}018 (artifact Table~A12). In the replay the mask costs 15.5\,$\mu$s on 161 candidates and 15.7 on 401 rows, a per-correction floor the candidate count does not move, so the 2.6\,$\mu$s probe buys no saving; only at $k=165{,}563$ does the scatter fall below the sequential pass. The crossing is a property of the mask's granularity and of the access path, not of 401 rows.\looseness=-3" + "\n\n" + r"\paragraph{The closed loop: one correction sequence, one maintainable index}",
)])
print('done')