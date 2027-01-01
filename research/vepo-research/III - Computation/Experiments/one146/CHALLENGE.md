# Independent lower-bound review

2026-12-19T18:22:19Z. Inference cost unknown. Paper review only.

The predicted lower bound holds for arbitrary orders and overlapping successful lists. Write (C) for submitted positions, (U) for unexposed statuses and (s=lfloor p^afloor). It suffices to consider policies with (mathbb E C=O(plog_2 p)). An extra is a success or repeated diagnostic. Phase one runs through the first extra, phase two runs through the second, and a phase can end at termination. A query with (q) distinct fresh positions before its first known loss (or in its entirety when there is no known loss) exposes at most two statuses in conditional mean and gives an extra with conditional probability (2^{-q}). These facts use the fair independent unread statuses and first-loss order.

After the second extra, a history with (U=u>0) must have used one success and one repeat. Two successes would leave an all-healthy unknown continuation whose records cannot all be retrieved. Every subsequent query while (U>0) contains all fresh positions and no known loss. Otherwise, on the all-healthy continuation it would repeat a diagnostic or spend the last success while omitting a healthy record. Until (U) drops below (u/2), each query costs at least (u/2) and reveals at most two statuses in mean. Thus conditional remaining mean cost is at least (u^2/8), and (mathbb E U) at the second extra is (O(sqrt{plog p})), with (U=0) if there is no second extra.

Fix (0<eta<1) and (0<epsilon<1). Count only queries starting with (Ugeeta p). In phase two mark those with (qle(2-epsilon)log_2 p). Each marked query has conditional probability at least (p^{-2+epsilon}) of producing the second extra, while leaving at least (eta p-O(log p)) statuses. There is at most one marked second extra. The conditional quadratic cost just proved therefore yields an expected (O_eta(p^{1-epsilon}log p)=o(p)) marked phase-two queries.

In phase one mark queries whose entire submitted length is at most (w=lfloor(1+a-epsilon)log_2 pfloor). Let (E) be the event that a marked query gives the first extra, and let (d=lfloor s/(4log_2 p)floor). Consider any actual mask on (E) for which a phase-two query submits at most (d) positions. Hold its prior history fixed and change the fresh positions before its first known loss to healthy. This is a valid alternate continuation producing the second extra, either by success or repeat. It differs from the actual mask only inside the second query. Before this forced extra, the only possible delivered records came from the first-extra query. At most one success remains after the forced extra. Its list, or the empty list if there is no more success, must agree as a set with the actual healthy set off the two extra queries. Every position of the last successful list is healthy on the altered mask, and every healthy record outside the two queries still needs delivery. Overlap does not change either implication.

Thus the actual mask lies within Hamming distance (d+w) of a dictionary list viewed as a set or the empty set. The global exceptional probability is at most
[
(2^{p-s}+1)2^{-p}sum_{i=0}^{d+w}inom pi=2^{-Omega(s)}.
]
Indeed (d+wle s/(3log_2 p)) eventually, and the logarithm of the volume is at most (log_2(d+w+1)+(d+w)log_2 p).

After the first extra on (E), at least (eta p-w) statuses remain. Follow the policy until (U<eta p/2). Given that first-extra history, the stopped segment needs (Omega_eta(p)) queries in conditional mean because it exposes (Omega_eta(p)) statuses. Off the exceptional masks each such query costs at least (d), in phase two by the Hamming argument and after phase two by full coverage of the unknowns. A mask can contribute at most (p+3) queries, so
[
mathbb E Cge dleft(Omega_eta(p)Pr(E)-(p+3)2^{-Omega(s)}ight).
]
Consequently (Pr(E)=O_eta(log p/d)+2^{-Omega(s)}). The hazard of producing the first extra at any marked phase-one query is at least (2^{-w}), and these first-extra events are disjoint. The expected number of marked phase-one queries is therefore at most (2^wPr(E)=O_eta(p^{1-epsilon}log^2 p)=o(p)).

Across the counted portion of phases one and two, at least ((1-eta)p-o(p)) statuses are exposed in expectation. Truncation can discard at most (eta p) statuses on a path that reaches the cutoff, and the mean number remaining after the second extra is (o(p)). The conditional exposure bound of two gives at least ((1-eta)p/2-o(p)) counted queries in expectation. Removing the marked queries leaves this bound unchanged at leading order. Every remaining query costs at least ((1+a-epsilon)log_2 p-O(1)). Letting (eta) and (epsilon) decrease to zero proves
[
liminf_{p	oinfty}rac{mathbb E C}{plog_2 p}ge rac{1+a}{2}.
]

The comparison uses a repeat cap on every mask. Its argument after the second extra relies on this cap, as does the bound of (p+3) query appearances.
