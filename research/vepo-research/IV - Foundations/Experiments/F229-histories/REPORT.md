# How many integration histories suffice for every local verification?

A project has n≥1 one-time changes and a partial order of prerequisites. Each reachable state is an ideal, a set containing the predecessors of each included change. A legal integration history applies all changes in some linear extension. Its prefixes include the empty and complete states. Each verifier has a known scope of at most k changes. Its arbitrary deterministic output depends only on which of them have been applied. Every prefix in a replay permits every such observation, and identical local states can reuse results across histories.

The task is to guarantee that every verifier passes in every reachable state. The cost here is complete integration histories. There is no direct random access to a desired state except via a history. This matters for testing deployed sequences, migration scripts and prefix-only test environments. Vepo itself may provide richer random access. Receipt fidelity, locality and state independence are assumptions, not consequences of a merge.

A pattern consists of disjoint required and forbidden sets A,B with |A|+|B|≤k. It is feasible iff no element of B precedes an element of A. Equivalently the downset of A avoids B. A history covers it iff all of A precede all of B. On the all-pass transcript every such pattern on the requested scopes must be covered. Otherwise a verifier failing only there cannot be distinguished. Conversely coverage suffices. Thus adaptive scheduling gives no improvement to worst-case zero-error history count. The worst verifier family asks for all scopes.

## Theorem

For fixed k≥2, let 1≤w≤n bound width from above, and s=min(w,floor(k/2)). The worst optimal number of histories over n-change projects of width at most w is

    Θ_k(w n^(s−1)).

A fixed constructive schedule suffices. Width is an upper limit. Prescribing exact width w=n forces the antichain and changes the answer.

At k=2 this task is exactly [Dushnik–Miller order dimension](https://fa.ewi.tudelft.nl/~hart/set_theory/material/dushnik_miller-partially_ordered_sets.pdf). On unrelated changes [sequence covering arrays](https://ymchee66.github.io/home/PDF/seqcov.pdf) require every internal order of a scope. Our tests ask only for cuts with all positives before all negatives. Dependencies restrict the available histories. The result quantifies the joint dependence on width and scope size for this prefix criterion. No absolute novelty claim.

### Constructive upper bound

Partition into at most w chains by [Dilworth's theorem](https://encyclopediaofmath.org/wiki/Dimension_of_a_partially_ordered_set). Suppose first |A|≤floor(k/2). Remove all but the greatest required element on each occupied chain, leaving at most s generators of the same ideal. Choose one occupied chain and fix the other at most s−1 generators. As the element on the chosen chain increases, the generated ideals are nested. One linear extension visits every one as prefixes, by taking successive ideal differences in a common topological order. This witnesses all corresponding patterns at once. Empty A is free. Apply the dual construction for small B, now using complements of generated upsets. In the original ascending order on a varying chain these complements already increase.

Thus at most 2w Σ_{j=0}^{s−1} binom(n,j) histories suffice. The dependence is on how many generators of a cut must be fixed simultaneously. It is unaffected by how expensive the local predicate is to compute. Optimizing only on requested scopes may save more.

### Lower bound by disjoint groups of layers

Assume n≥2s. Put d=max(1,floor(w/(2s))) and L=floor(n/(2sd)). Form s disjoint components. Each is an ordinal sum of L layers, so every change in an earlier layer precedes every change in a later one. For d≥2 the layer is the standard example with 2d elements a_i,b_i and relations a_i<b_j for i≠j. Its width is d by a derangement into d chains. The designated pattern for label i includes b_i and excludes a_i. Such patterns are feasible individually but any one history can realize at most one label in this layer. Two distinct labels imply contradictory orderings. For d=1 take a two-element chain with the pattern cutting it in half. Add unused changes as a final chain above everything. Width is at most w.

Choose one layer in each component with a fixed sum of layer numbers maximizing the number of such vectors. There are at least L^s/(sL) vectors. For each take all choices of d labels per component. Each joint pattern has scope 2s≤k and can be realized by merging the relevant local prefixes before the suffixes. Different vectors with the same sum are incomparable, so cannot be visited on one history. At the same vector different labels conflict. This forces at least d^s L^(s−1)/s histories. Since d=Θ_k(w) and dL=Θ_k(n) this proves the order. For n<2s the expression is bounded in terms of k. Sol poset229 independently obtained both orders, using the last start of a joint interval in place of a fixed layer sum.

## Two separations

* Two chains of m changes each give an (m+1) by (m+1) grid. A cut in each chain is specified by its last included and first excluded element, dropping absent endpoints. Thus four-change scopes force every grid point. Exactly m+1 histories suffice and are necessary. Use one history per horizontal level and count the m+1 points on the middle antidiagonal. Yet three-change scopes cost at most four for all m.
* Dimension two and disjoint triple scopes can require linearly many histories. For i=0,...,m−1 take x_i=(2i,2(m−i)), a_i=(2i−1,2m+2), b_i=(2m+2,2(m−i)−1). Order by strict increase of both coordinates. This is the intersection of two orders, breaking ties by decreasing other coordinate. Include a_i and b_i but exclude x_i in the i-th pattern. Every other x_j is required by one of these two inclusions and x_i is required by neither. Thus any history witnesses at most one of the m feasible patterns, although the listed triples have disjoint scopes. Distinct write sets alone cannot remove integration dependencies.

## Checks

Run Python 3.13 -B revised.py, hard.py and grid.py. All naturally numbered orders through n=5, including 357 at n=5, pass full projected prefix coverage for each k=2,...,n. The first draft check.py reversed an already increasing list of dual cuts and stopped on a nesting assertion at n=2. Retained with fix.md and empty first.txt. hard.py checks coordinate relations, interior cuts and small incompatible products. grid.py checks all boundaries and the exact construction through m=31. Counts 40578+86054+11439 plus a 20-case reserve for the failed draft. Inference unknown. These are bounded structural checks, not elapsed-time predictions.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 1559086314eb8eed4930b9a059f42b50f5ea63f8e5d92bd0efe128a072ac4888.

Next ask for exact width near n. Can the small population outside a maximum antichain dominate verification? What changes when Vepo can jump directly to an ideal and the conserved cost is the number of distinct built states?
