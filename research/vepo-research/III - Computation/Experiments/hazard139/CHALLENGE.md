2026-12-19T17:54:13Z
# Independent paper challenge

One review under the existing plan. Inference cost unknown. The three predicted leading rates hold under the stipulated interface, interpreting a failed call as returning the first failed payload and the earlier statuses, with healthy diagnostics returned by successful calls.

Write (n) for unresolved statuses and (h) for certified healthy cells whose diagnostics are outstanding. Conditional on a history, all unresolved statuses remain independent fair bits. Each failure requires its own call to obtain its payload. Repeating a known failed cell gives no information and cannot help, so the permitted number of successes is at most (k). If a call includes (a) unresolved cells, its conditional success probability is (2^{-a}). Its expected unresolved-status progress is (2(1-2^{-a})), including progress on success. Certified healthy cells do not affect either formula.

## One remaining success

On the all-healthy continuation from any history, the next call must deliver every outstanding diagnostic, because that call succeeds and uses the last success. Thus every call must submit all (n+h) outstanding cells. On failure, one outstanding cell is removed and all earlier healthy cells still need their diagnostics. Given (r) failures the cost is (sum_{i=0}^{r}(n+h-i)), allowing a zero final term. Since (r) is binomial with parameters (n,1/2), the expected cost is exactly
[
F_1(n,h)=3n^2/8+5n/8+hn/2+h.
]
In particular this gives the asserted (k=1) rate.

## Two-success lower bound

The upper construction below makes it sufficient to consider policies of expected cost (O(plog p)). Fix (0<epsilon<1/2) and count calls in the prefix ending at the first success or the first time (n<2epsilon p), including the terminal call. Let (M) be the number of prefix calls and (H) the expected sum of (2^{-a}) over them. Conditional success probabilities imply (H) is exactly the probability of a prefix success, since the prefix stops at its first success.

A prefix success with (a<epsilon p) leaves at least (epsilon p) unresolved statuses. Its conditional expected continuation cost is at least (3epsilon^2p^2/8) by the one-success formula. Its probability is therefore (O_epsilon(log p/p)). Prefix calls with (ageepsilon p) have total success probability at most ((p+2)2^{-epsilon p}). Hence (H=O_epsilon(log p/p)). With probability at least (1-H) the prefix removes at least ((1-2epsilon)p) unresolved statuses. Each prefix call has conditional expected progress at most two, so (mathbb E Mge (1-H)(1-2epsilon)p/2).

Normalize expected prefix call counts into a probability distribution of widths (a). Jensen's inequality for (2^{-a}) gives a lower bound on expected submissions of
[
(mathbb E M)log_2ig((mathbb E M)/Hig)
ge (1-2epsilon-o(1))plog_2 p.
]
Letting (epsilon) tend to zero after taking the asymptotic lower limit establishes the coefficient one.

## Constructions and the remaining lower bound

For two successes, while (n>L=lceil 2log_2 pceil), submit exactly (L) unresolved cells per call. On a success during this phase, switch immediately to the one-success policy. The expected number of phase calls is at most (p/[2(1-2^{-L})]), by summing conditional progress. The chance of a phase success is at most ((p+2)2^{-L}), so its expected continuation cost is (O(p)). Upon reaching (nle L) without a phase success, submit all unresolved cells repeatedly until they are resolved, then fetch all outstanding certified healthy diagnostics in one call. This uses at most two successes and costs (O(L^2+p)) after the phase. The same bound (plog_2 p+O(p)) holds uniformly from states with (n+hle p).

For three successes, use the same phase with (L=lceillog_2 p+2log_2log_2 pceil) for sufficiently large (p). On a phase success switch to the two-success construction. Its expected contribution is (O(p/log p)), using the uniform bound and the phase success probability bound ((p+3)2^{-L}). Use the same two-success finish if the phase reaches (nle L). This gives ((p/2)log_2 p+O(ploglog p)) for three successes and hence for every larger budget.

For any fixed (k), use all calls as the prefix in the Jensen argument. The expected sum of hazards over all calls is the expected number of successes, at most (k). At least (p/2) calls are required in expectation, since all (p) statuses must be resolved and each call has expected progress at most two conditional on its history. The resulting cost lower bound is ((p/2)log_2(p/(2k))) for sufficiently large (p). This matches the coefficient for fixed (kge3).

The two-success proof depends on the quadratic continuation cost even when all outstanding certified healthy diagnostics can be bundled with the final success. Its threshold on post-success unresolved statuses is essential. A large-width call can succeed while crossing that threshold, so its probability must be bounded separately.
