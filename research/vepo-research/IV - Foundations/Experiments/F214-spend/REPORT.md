# Pricing useful investigations before acquiring their evidence

Assume each paid investigation delivers its specified upper-bound attestations. The F211 model already permits joint failures. This is a prospective contract valuation in file-read units, conditional on the line claims and fault model. No assumption that a generic agent will deliver such a claim for free or that the price captures unknown inference costs.

## A computable predictor

For the resulting protected graph G let m be its edges, ν its maximum matching size and v its number of nonisolated vertices on both sides. Let S=n²−W be savings over full verification. Then

    (m−ν)/2 ≤ S ≤ m−ν,
    (2m−v)/4 ≤ S ≤ 2m−v.

For the upper bound extend a maximum matching to a permutation. Every other assigned position lies outside G by maximality. All outside cells and all matched positive cells are mandatory. For the lower bound inspect all outside cells. A residual of side s≤ν has at most m edges, so at most (m+s)/2 inside reads suffice by F212–213. The second bounds follow from 2ν≤v and v−ν≤m. For the latter, take one spanning tree per nontrivial component and observe that the number of components is at most ν. The matching bounds are sharp for complete support and for a single star. Even a large protected matching in isolation saves nothing.

Suppose each cell is protected exactly when all members of one specified set have been purchased. To maximize the proxy 2m−v less a multiple of the price, use [maximum closure](https://doi.org/10.1287/mnsc.22.11.1268). Give each cell reward two, require its row and column nodes at unit cost and its investigation nodes at scaled price. For fixed purchases, adding every enabled cell never decreases this objective since it adds at most two new incident nodes. One min cut thus suffices. Using price multipliers four and one gives certified lower and upper bounds on optimal profit after dividing the first objective by four. General alternatives of several sufficient witness sets are outside this closure argument.

## Even a single failed agent changes selection

For row caps alone the value of t protected rows is C(t)=B(n)−B(n−t), B(j)=j(j−1)/2, by F209. With reliable reports the protected rows are a union. C is nondecreasing with decreasing increments. The resulting value is monotone submodular, so greedy under a cardinality budget has the [classical approximation guarantee](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf).

With one possible failure, make one row per edge of an investigator graph with p edges and let just its two endpoints attest that row. Give no column evidence. A row becomes protected precisely when both endpoints are bought. For n>p the value increases strictly with induced edge count. The cardinality problem is exactly [densest k-subgraph](https://users.cs.utah.edu/~bhaskara/files/dksubgraph.pdf) in optimizer order. Even a single edge disproves diminishing returns. This reduction uses two equal-credibility witnesses per useful row.

## Even strict profitability is NP-complete at uniform prices

Consider the decision whether any team has C(t) strictly greater than its acquisition cost in this two-provider model. Verification is polynomial. Given a [CLIQUE](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf) instance on N≥1 vertices seeking k with 1≤k≤N, add U=12(N+1) universal vertices joined to one another. Write K=k+U. A K-clique exists exactly when the original graph has a k-clique. Set

    n=floor((3K²−4K+4)/4),     price c=floor((C(B(K))−1)/K).

Since K≥25 and N+U≤13K/12, n>B(N+U). Add unattested rows as necessary. Among j-vertex teams the best possible value per agent is bounded by

    f(j)=C(B(j))/j = (j−1)(n−1/2−j(j−1)/4)/2.

Its forward difference equals (4n−2−3j²+j)/8. This decreases strictly for j≥1. At j=K−1 it exceeds one, and at j=K it is below minus one. Thus every other cardinality has average value less than f(K)−1≤c. At K one missing edge costs n−B(K)>K in value, more than the entire positive margin of a clique, which is between one and K. Exactly the K-cliques are profitable. The reduction uses polynomial-size boards and integer prices.

## Certificates and a false negative

Sol price_choice proposed tangents. For an integer anchor a from zero through p, λ=n−1/2−a is positive. Then

    C(t)=λt+a²/2−(t−a)²/2.

Solve maximum closure with edge reward λ and implication arcs to both paid endpoints. The optimal linear profit plus a²/2 is an upper bound and the returned team's actual profit a lower bound, equal if it gives a induced edges. Combine all anchors by taking the greatest lower bound, including the empty option, and the least upper bound. For a star on five agents, n=5 and price two, the center with three leaves earns one. The linear maximizers are only the empty or complete team, both earning zero. The upper bound is two. An unresolved interval cannot justify refusing all purchases.

## Controls

Run Python 3.13 -B masks.py for exact savings over all masks through side four. The predictor factor four has tight endpoints even at side two. Run price.py for threshold arithmetic through K=500 and complete small reductions. Its guard fires during the N=5 tests, rerun separately by five.py. Run tangent.py for enumerated linear optima on every nonempty graph of three to five vertices, n=p+1 and integer prices one through floor(B(n)/2). Even allowing the best tie at every anchor, 476 of 8264 instances missed a strictly profitable opportunity. At 2260 instances the interval collapsed. Counts 73562+185000+163840+90139 guarded graph, game, team, anchor and numerical cases. Inference unknown.

Saved 83130c1b2ce38f1e545caccbaa0408715c72f8a213b2b232a7a4b7a8735146b8, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 78c4f46ae82a7eb3aeac1854d2aef0b500829d9abfb234584fd8419416cf2edd.

Next implement a bounded planner with certified intervals and exact fallback. Can a verification contract report where inference is economically justified even when a global optimum is out of reach?
