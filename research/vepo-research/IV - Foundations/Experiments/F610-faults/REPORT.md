# Two different prices of faulty comparisons

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5996dfaa425304127b8c5e9760d6a753e729dd318917fa65994109c91908639b.

For each requested pair of possible single changes demand at least d≥1 distinguishing tests, allowing d to depend on the pair. Repeated comparisons are allowed. To correct f arbitrary wrong tests and g erased tests it suffices and is necessary for pairwise separation to demand d=2f+g+1. Indeed two different true transcripts could otherwise erase g differing entries or fewer and split the rest between two budgets of f. This concerns a fixed simultaneous panel.

## Independent errors by comparison

Replace unit demand weights in F609 by d, using lower bounds d on both arc masses. The exact integer optimum is still ceil(W/2) with W the minimum circumference. Necessity counts endpoints. At the next even circumference the longest-path potentials are integral. Place each position i at its potential x_i on this integer circle of length 2b. Use b tests for the opposing unit boundaries. For two positions at directed distance z, exactly min(z,2b−z) tests differ, since traversing a shorter arc crosses no pair twice. Equal offsets are allowed, constant comparisons can be omitted. Thus the circumference bound is attained simultaneously.

## Shared errors by snapshot

Instead an affected endpoint permits arbitrary outputs on every incident comparison. The true answers for a demanded pair differ exactly on the crossing edges of its partition of the endpoint set. Robust separation requires that the minimum vertex cover of this bipartite graph have size at least d. A smaller cover can split among erased endpoints and two possible faulty sets, fabricating the same observed transcript. Conversely without such a cover an honest comparison distinguishes the possibilities. Here erased endpoints are known. By [Kőnig's theorem](https://arxiv.org/pdf/2009.03780) this is the maximum crossing matching size. A repeated comparison no longer raises it.

## A sharp parity penalty

Take n physical endpoint domains on a circle and demand a matching of size d across every circular cut into contiguous sides of size at least d, 1≤d≤floor(n/2). For odd n let q be the least odd integer ≥n/(n−2d). The exact edge count is

    n/2 for even n,    (n+q−2)/2 for odd n.

A d-window must match every one of its endpoints outside. This forbids isolated vertices. For odd n pick any odd connected component of size u. Its intersections with d-windows have average du/n and each contains at most (u−1)/2 vertices. Thus u≥q. Connectivity costs u−1 edges inside and the rest require at least (n−u)/2. Sol gave this proof in the tight case d=(n−1)/2 where connectivity of the entire graph is necessary.

Pair opposite vertices on even circles, attaining the maximum possible crossing matching for every interval. On odd circles of size 2p+1 use the step-p cycle with one edge deleted. A p-window contains no cycle edge. Before deletion its crossing subgraph is a spanning path since the complement has exactly one internal edge. After deletion the path or its two parts have a matching of size p by parity. Every shorter window extends into a p-window so can also be saturated.

For odd n select q endpoints by marking i where floor((i+1)q/n)>floor(iq/n). Use the odd construction on them and the even one on the rest in inherited order. Any t-window contains floor(tq/n) or ceil(tq/n) marks by telescoping, likewise for the unmarked count. For d≤t≤floor(n/2) the unmarked vertices there number at most half their population. At t=d the marks number at most (q−1)/2 by choice of q. At larger t they exceed that threshold by at most one, costing at most one match out of t. This proves sufficiency.

With five domains and d=2, four comparisons are necessary. Three suffice under independent test failures by taking every gap once plus a duplicate then pairing opposite endpoints. The domain convention is essential. Treating the first and last snapshot as one domain produces a circle with one site per gap. If they are individually reliable or fail separately, count those physical endpoints separately.

Python3.13.12 -B offline.py checks all uniform designs through n=15, excludes all triples at n=5,d=2 and tests weighted independent repeats for demands 0..2 through four positions. 545772 inclusive units. Inference unknown. Next solve arbitrary shared-failure demands with distinct physical first and last snapshots.
