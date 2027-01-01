# Which pairs should a verification budget buy?

For a finite nonempty set of branches let 1 denote a hit and 0 a failure. Each branch is fair. The calibrated joint laws are exactly independent pairs on edges of a graph G. No constraints on other pairs or larger groups. Write w(G) for the greatest possible probability that all branches fail. This is a design problem about known laws, separate from their statistical cost of acquisition.

## Exact geometric representation

Add a vertex joined to every original one to form H. Let d be the maximum constant such that the vector with every coordinate d lies in the convex hull of the cut incidence vectors of H. Then

    w(G)=1−1/(2d).

Fix the new vertex to zero and label the others by their outcomes. All requirements hold exactly when every edge has disagreement probability 1/2. The unique empty cut assignment corresponds to all zeros. Conditioning it out gives the upper bound. Conversely a distribution realizing d has no mass at the empty cut by maximality, and mixing that cut back in proves equality. Sol graph_loss independently derived this representation.

This is an equality-constrained version of [Šámal's fractional covering by cuts](https://arxiv.org/pdf/0911.2589). A covering that achieves at least the stated disagreement on every edge can violate the prescribed pair laws. We need equality and use a suspension. We do not assume that the two graph parameters coincide.

Let s be the least real ≥2 allowing unit vectors with inner product exactly −1/(s−1) on all H edges. This is strict vector coloring. Then

    (2/π)/s ≤ w(G) ≤ 1/s.

Indeed a random sign assignment realizing d gives unit random variables with common edge inner product 1−2d, proving the upper bound. Conversely cut the optimal vectors by a random central hyperplane. Each edge is separated with probability 1/2+arcsin(1/(s−1))/π by rotation symmetry. Therefore w≥b/(1+b) with b=2 arcsin(1/(s−1))/π. Using arcsin x≥x proves the inequality. The hyperplane comparison follows the method in Šámal. Optimality of the universal lower constant is left open.

## Exact price of a pair budget

With n available branches and at most m pair laws, let t≤n be maximal with binom(t,2)≤m. An optimal design measures a clique on t vertices. Every graph with the budget admits a proper t-coloring. Otherwise a minimal induced subgraph requiring more than t colors has minimum degree at least t and at least t+1 vertices, exceeding the budget. For n=t the coloring is immediate. Reusing one random bit per color from a pairwise independent t-bit law meets every measured constraint. This gives the converse even if some colors are unused. A clique forces those t-bit constraints and unused branches can copy any clique vertex.

Thus the minimum failure is 1/(t+1) for odd t and 1/(t+2) for even t. For odd t, with hit count K use the square (1−2K/(t+1))², of expectation 1/(t+1), majorizing the all-miss indicator. For even t=2j use (1−K/j)(1−K/(j+1)), nonnegative on the count lattice with expectation 1/(t+2). Equality is attained for odd t by the two-point count law on 0 and (t+1)/2 with the stated empty mass, choosing a uniform hit subset. Its first two factorial moments are t/2 and t(t−1)/4. For even t delete a coordinate from the t+1 construction, which cannot create a new empty set.

## Two matched graphs with different answers

For any G with an edge, w≤1/4. Sol's sharper criterion is w=1/4 exactly when the fractional chromatic number is at most three. At equality the zero set conditional on not all zero must be independent, with inclusion probability 1/3 at each vertex. Three times that distribution is a fractional coloring. Conversely divide the coloring weights by three, pad with the empty set and thin inclusions to exactly 1/3, then mix the full vertex set back with mass 1/4.

Take K_{8,5} plus three isolates. It has 16 vertices, 40 edges, clique number two and w=1/4. Compare the graph on even subsets of five coordinates, adjacent at symmetric difference of size four. It has the same three statistics. Translation by symmetric difference and permutation of coordinates act transitively on vertices and on edges. Distinct neighbors of the empty set differ in two positions so there are no triangles.

**Claim.** In the second graph w=9/38. For every possible zero set S, write s₀=|S| and e for induced edges. Then

    3e−4s₀+20 ≥ 0.

For s₀≤5 this is immediate. A maximum independent set has size five. Translate to include the empty vertex. The remaining pairs must be pairwise intersecting, hence either a star or contained in a triangle. Equality forces a full star. Any outside vertex has at least two neighbors in that independent five. A pair avoiding the center is disjoint from two star pairs. A four-set is adjacent to the empty vertex and to a star pair meeting it in exactly one place. For size six or seven, an induced graph with at most s₀−5 edges would contain an independent five by deleting one endpoint per edge, contradicting these external degrees. Thus sizes six and seven require at least two and three edges respectively.

For s₀≥8 let A be adjacency. By counting two-step walks A²=3I−2A+2J where J is all ones. Nonadjacent distinct vertices differ by a pair and have two common neighbors. Thus on the orthogonal complement of constants the smallest eigenvalue is at least −3. Project the set indicator onto the constants and the complement to obtain 2e≥5s₀²/16−3(s₀−s₀²/16). This gives the required inequality for s₀≥8 with equality possible at eight.

Now E s₀=8 and E e=10, so the expected slack is 18. At the full set slack is 76. This proves the upper bound. Use full set with probability 9/38, a uniformly translated and permuted independent five with probability 24/38, and a similarly moved eight with four edges with probability 5/38. Such an eight is the set of even subsets avoiding a fixed coordinate, whose induced graph is a matching. The two expectations are correct, and transitivity gives every individual constraint. This proves equality. Adding the same number of isolates preserves the separation at arbitrarily low edge density.

## Evidence

Python 3.13.12, python3.13 -B check.py. Enumerated all 65536 zero sets with a deletion recurrence, obtaining 70 distinct pairs of vertex and edge counts. Searched mixtures of full and two other statistics. Exact optimum and supports match the independent inequality proof above. Charged 135764 of 200000. Costs of inference unknown. Evidence manifest d25b834fb901148c359b8717081de37e08442e67ef1b48609574c1e7fa756edc. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7603e28bbab50d4ec4042bc1bd088db3ef5cff1002ef9fac763c8a1fa56267c9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The cut identity and examples apply to unbiased starts, without hidden ancestry or conditioning. The budget proof uses only coloring and complete-set joint laws and also works at any common bias, with the complete-graph moment problem replacing the displayed values. Can higher-order queries improve the square-root dependence on the number of measurements?

