# Maximum independent freedom at an optimal schedule

Use a WAVES.md batch. Phase numbers are labeled from zero and empty
phases are permitted. solve(batch, phases) minimizes worst visibility
changes, counting all assignments attaining that optimum. With
menus=True give each job its own nonempty set of phases. Maximize
the product of menu sizes subject to **every combination** being
optimal for the original cost. Count all largest such menu systems.
allowed follows batch.order. The jobs may choose independently,
including at different times. This says nothing about intermediate
semantics outside the visibility model.

## A local lifting rule

For any finite sum of local costs, replace each variable's domain by
the nonempty subsets of that domain. On each factor take the uniform
average over its local product of subsets. Minimize the sum of these
averages and break ties by maximum product of subset sizes.

The sum is exactly the expected cost of independent uniform choices.
It cannot beat the original optimum. Singleton menus attain that
optimum, and every combination in a menu product has positive mass.
Hence equality holds exactly for products consisting entirely of
original optima. This eliminates universal quantification without
adding any interaction edges. It also works with any distribution
positive throughout each product and having locally computable
marginals. The code uses uniform probabilities with exact scaling by
the squared least common multiple of the possible menu sizes for
our pair costs.

## Elimination

Use [Dechter's bucket elimination](https://doi.org/10.1016/S0004-3702(99)00059-4).
Choose a vertex of minimum fill, preferring lower degree then index.
Join its neighbors into a clique and remove the vertex, repeating.
For every assignment on the later neighbors, minimize over the
removed label. Combine original factors charged at this vertex with
summaries from previously eliminated regions that meet it. Charge
the volume of the removed label once. Add losses, multiply volumes
and multiplicities. Add multiplicities on tied objectives.
Pass one table to the earliest surviving neighbor. An empty boundary
finishes a component.

Each summary is the optimal loss, largest volume, count and one choice
inside the region, given its entire boundary. Its children represent
disjoint removed jobs, and every remaining dependency on that region
meets the boundary by fill. This proves the recurrence by induction.
Choose labels in reverse elimination order. verify deterministically
recomputes all tables and compares, so this is a replay certificate
with no verification speed claim.

For h phases and peak later neighborhood w, the number of tested
labels per step is at most r^(w+1), with r=h or r=2^h-1 for menus.
Each includes polynomial indexing and arithmetic work. The limit
bounds the sum of these candidate counts before computing tables.
The fill heuristic need not minimize width. Constraints on the
original graph do not have to fit the chronological frontier.

## Why many optimal assignments need not mean much freedom

For two phases put reward w on each arc i to j when x_i=0 and x_j=1.
At a fixed optimum let F be the coordinates that can individually flip
without loss. For a set of flips the gain is the sum of single gains
minus w(1-2x_i)(1-2x_j) for every internal arc. Any adjacent members
of F have the same initial value, else flipping both improves the
optimum. Thus subsets of F are freely flippable exactly when they are
independent sets. Even checking just the full subset suffices within F.
More generally around any optimum of a pairwise objective it suffices
to test all single and double changes in a product containing it.
After subtracting single gains, all mixed terms then vanish.

Every undirected graph can arise. Orient edges forward with unit
weights. Add a sink t, a source s and a heavy arc s to t of weight
greater than twice the edge count. From each original v add an arc
to t weighted by its original indegree when positive. All arcs follow
a topological order and can be realized by temporary atoms under full
undo. Every optimum fixes s to zero and t to one. After removing the
anchor reward the score is the original edge count minus the number
of edges with both endpoints set to one. Consequently optima are
exactly independent sets of ones, with a known all-zero optimum on
the original vertices. Largest two-phase menu volume is two raised
to the independence number even allowing arbitrary base optima.
Indeed all freely varying vertices must form an independent set.
Every singleton optimum and its subsets in this construction are
also realized by the corresponding downward family of sets.

This gives NP-hardness of maximizing independent choice even with an
optimum supplied, and counting individual optimal assignments with
known optimal score is #P-hard by complementing vertex covers
([Provan and Ball](https://doi.org/10.1137/0212053)).
The binary characterization and compensation construction were
independently supplied by Sol phase_faces.
