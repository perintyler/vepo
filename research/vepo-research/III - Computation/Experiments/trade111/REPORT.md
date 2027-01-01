# Optimal changes at a given number of shared interventions

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Count each visit to a queried mask including repeats against a budget M, all-present start and finish. Individual file toggles cost one. Need every weight zero through two trace per d-set as in masks109.

For d=2,3 and M≥96 ceil(log₂ n), the optimal toggle count up to absolute factors is

    n max{1, log n / log(1+M/log n)}.

For any fixed d≥4 it is Θ(n log n) as soon as M≥C_d log n for a sufficiently large constant depending on d. The moves110 lower bound is independent of budget. The upper bound visits the masks109 sparse family. No feasibility claim below these sufficient thresholds. Sol audited both transition proofs in CHALLENGE.md.

## Proof for two and three

Each column needs a toggle and restoration. Let T denote total and N=M+1. At least half the columns have at most k=floor(2T/n) changes in the sequence sampled at query stops with zero endpoints. All switch sets among N gaps are distinct because singleton traces distinguish each pair. For 1≤k≤N this implies n/2 ≤ (eN/k)^k by the standard binomial sum bound. Put H=ln(n/2) for n≥4 and a=ln(e(1+N/H)). At k=H/(4a), k ln(eN/k)<H because ln(4a)<3a. Monotonicity on (0,N] gives k>H/(4a). Larger k>N is already sufficient. This yields the asserted lower bound. Small n use 2n.

The upper construction uses [perfect hash families](https://users.cms.caltech.edu/~schulman/Papers/splitters.pdf) to separate triples and then an ordered tour to realize all the traces. Put L=ceil(log₂ n) and q=min(n,floor(M/(16L))). If n≤q assign a different color to every candidate. Otherwise q≥6. For each round construct q groups, assigning vertices one at a time. Give each pair weight equal to its multiplicity among still-unseparated triples. Use the group with minimum total weight to already placed members. Each placement pays at most 1/q of the incident weight to earlier members. At most three times the previous triple count divided by q survives, since every surviving triple has a monochromatic pair. Thus t≤ceil(3 ln n / ln(q/3)) rounds suffice, also t≤3L. If n≥3 a triple-separating family separates pairs too. The n=2 case uses individual groups.

Query empty once, then each group and its complement per round. On a separated triple the complements supply the pairs. This needs at most 1+2qt≤M stops. Resetting to zero for each group and to all ones for each complement costs ≤6n changes per round. Sol's ordering groups all complements across rounds for ≤4nt+2n. Since ln(q/3) is comparable to ln(1+M/L) before the cap, and the capped case uses one round, this proves the claim. Deterministic construction as implemented uses explicit triples. Computing the grouping is additional work to be amortized.

## Evidence

Run python3.13 -B test.py under Python 3.13.12. Two identical passes, each generating 1373 visits and 13394 toggles across 17 parameter choices, checking all 393436 triple instances plus 496147 triple participations in grouping. Output columns n,M,q,t,visits,distinct,toggles. At n=72 using six groups took 85 visits and 2366 toggles. With 72 groups it took 145 and 426. The budget is a sufficient bound with slack. A common intervention can cost one native call per observer. These bounds do not reduce that bill. The next practical question is whether observations of related path lists can be composed in Vepo.
Evidence manifest SHA-256 b534148819a8769949629a7fe42ff7d8af64d5dbba360cd9747f7c8bd3bf4f85.
