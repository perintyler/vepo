# The exact additive constant of sharing a finite control word

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Independent identical copies, finite evidence states and actions, bounded row prices, full support on a finite input set, positive fixed headers from a finite alphabet. Stable snapshot. Batched row observations and charges are local and identical to executing committed actions serially. Idles are free locally. Every copy must complete on every input. Assume a finite unframed optimal decision tree. Let v be the one-copy unframed minimum expected cost and H the least sum of headers of a word on which one copy can achieve v, using adaptive subsets or idles. A finite common supersequence of the tree paths shows existence.

## Sharp expansion

For M copies the optimal expected total satisfies

    Mv + H − C exp(−cM) ≤ OPT(M) ≤ Mv + H

for some C,c>0. This refines packing175 in the fixed-header model. Running the H-witness independently and pooling each symbol proves the upper bound. The proof uses multiplicative trajectory rewards as in [risk-sensitive control](https://gwern.net/doc/statistics/decision/1983-howard-readingsondecisionanalysis-v2.pdf#page=417). Sol independently gives a proof by counting nonviable states. Finite-state processes admitting no finite optimal witness lie outside the statement.

For each chosen local action let its Bellman gap equal the expected row cost plus expected next unframed value minus current unframed value. Gaps are nonnegative. Given a full joint history the posteriors still factor, since each compatible local input can be substituted independently without changing the history. Consequently the expected total is Mv plus the expectation of the realized header bill B and the sum D of the local gaps. This telescopes also for unbounded stopping by truncation and bounded residual value, as any finite-cost policy stops almost surely.

For each word w cheaper than H, force that word and assign a local trajectory reward exp(−sum of local gaps) times the indicator of local completion. The best solo expected reward q_w is strictly below one. Otherwise finite maximization gives completion on every input using only zero gaps, contradicting H. Even with feedback between groups the best expected product reward is at most q_w^M by backward induction. Given each history and fixed local actions, independent successors make the product of the remaining value bounds factor, and each local factor is bounded by its solo Bellman maximum. Force the symbols by following the original policy on matching histories and idling after a mismatch. On the event of exactly w and D<H this reward product exceeds exp(−H). Hence that event has probability at most exp(H) q_w^M. No conditioning on a future word is needed. There are finitely many cheaper words. Only these events can contribute a positive deficit H−B−D, at most H each. This proves the expansion. The factorization and finite-word lower bound are useful Lean targets.

## Computing H

For packing175 enumerate all subsets of fresh rows plus all subsets of missing active classes on the symbol for immediate purchase. Include hedges. A packed repeat cannot be optimal because an already tested live row has at most one pending endpoint and the singleton is strictly cheaper. Retain only zero-gap actions, including idles. For a suffix maintain the set of states admitting exact completion on it. Start with completed states and prepend symbols by adding any state having an eligible action with every child in the previous set. Search by increasing total weight, dropping subsets dominated by earlier supersets because prepending is monotone. The first set containing the root proves H.

| menu | reachable states | settled sets before root | word | H | header cost from padding the older tree |
|---|---:|---:|---|---:|---:|
| singles |594|27|xxyyxxy|759|1193|
| allow packing |153|267|yxbyxybxbxyy|1334|1561|

One-copy row sums over 64 masks remain 152554 and 147514. The selected tables take 818 and 967 bytes. Across 4096 pairs total modeled wire is 22216784 and 22201055 respectively. Both still lose to the small-population priced policy in transport174. The theorem minimizes the limiting constant, not two-copy cost.

For a slot used on k masks, the independent witness pays its header with probability 1−(1−k/64)^M. Compare the mixed upper bound to any singles policy. Singles must pay at least 217 header bytes unless all gates are dead, in which case at least 108. At M=14 the mixed witness wins by at least 64.065 bytes in expectation rounded to three decimals. For M≥15 even charging all 1334 bytes suffices because 5040 M/64 + 217 − 109/64^M exceeds 1334. This is sufficient, not a necessary crossing. Variable counter widths require separate accounting.

Python 3.13.12. From a private adjacent copy run python3.13 -B fix.py separately with xy and xyb, then cert.py all to recheck emitted table actions on all masks and exact rational fees. The first attempt header.py xyb failed a Bellman invariant because the subset generator destructively narrowed its mask. fix.py preserves the original mask and checks outcome counts. Four passes total. No timing or new native execution. Next realize the mixed table with recovery on a larger private Vepo fixture.
Evidence manifest SHA-256 21b35769ecf7a70a1d5ae36c342176fc9f18d8116ccb2b3122171b33eb66cfd5.
