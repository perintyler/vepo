# Feedback complexity of witnessing a linear failure

A fixed unknown rational vector x includes a known one for offsets. A witness is a row j with all nonzero coordinates read and |a_j x|>c_j for a rational c_j≥0. Coordinates K are known. All unread values are possible. Deterministic search has r batches left and b additional coordinate readings on every path. This covers F70's splits with centers read at public maximum widths. Narrower bands preserve a positive guarantee if the maxima are still valid. Constraints linking answers require a new analysis.

## Exact geometry

Let H_K intersect all bands supported within K. Define

    P(K,r,b) = H_K ∩ ⋂_B project_K P(K∪B,r−1,b−|B|).

Use every nonempty batch of unread coordinates of size ≤b, none if r=0. Exactly observations inside P defeat guaranteed search. There is no present witness there and for each possible next batch some reply defeats search again. Replies can differ across alternatives. Along the realized path they extend to a fixed input. Conversely outside P either a present row fails or some batch has no defeating reply. Elimination preserves rational polyhedra with rational points in every nonempty fiber over a rational observation.

Keep bands |u x|≤t. A signed sum with coefficients α costs Σ|α_i|t_i. Projection retains exactly the band implications from canceling newly read coordinates in child rows and possibly raising the bound. This follows by LP duality on the child polyhedron, symmetric and containing zero with offset coordinate still free. Intersection pools these implications, allowing signed sums across *alternative* batches. A violated combination has a violated term. At an intersection select such a constituent. At a projection read the batch and follow the proof to a violated child inequality. At zero widths span the local rows and add for each batch the child span intersected with the rows supported on K. Search wins iff the observations violate that space. Storage can be exponential. F70 uses one unrestricted batch.

If only a promise of failure is given in an otherwise feasible system, answer along a satisfying vector until the last relevant unknown is requested. Before then the adversary could change one remaining relevant coordinate arbitrarily far. No measured row has failed yet, so this promise alone forces reading all relevant unknowns.

## Graph case

After possibly negating rows suppose each unknown has opposite unit coefficients in two distinct equations. Take rows as vertices and unknowns as edges of a connected graph G. If the sum D of known contributions satisfies |D|>Σ c_j then the exact optimum is

    T_r(G) = min over nonempty B ⊆ E of (|B| + max over components C of G−B of T_(r−1)(C)).

Singletons cost zero. No waves with an edge costs infinity. Batch B exposes all component totals since internal edges cancel. Some component exceeds its allowance in absolute value. Recurse there. Conversely put all D on any surviving component and zero elsewhere by routing the differences along a spanning tree of the connected quotient. Complete each zero component with every row zero by the same flow argument. Any wasted queries there can be answered consistently. A nontrivial active component has no fully read row. This proves the lower bound by induction. If |D|≤Σ c_j, distribute D within allowances then route for a satisfying assignment.

Unrestricted waves allow serialization. The recurrence gives edge ranking or tree-depth of the line graph. Compare the recursive tree formulation of [Parallel Edge Ranking of Trees](https://arxiv.org/pdf/2610.12438). The adversary uses conservation as in [Tseitin contradictions, Fact 2.1](https://www.cs.toronto.edu/~toni/Papers/tseitin.pdf), here with rational tolerances and a budget summed along the worst path through parallel batches. In comparison to [single-element recovery](https://arxiv.org/pdf/2007.06098), observations are restricted to coordinates and output needs a locally measured contradiction. This is a synthesis without a priority claim.

A path of N edges has the F66 threshold ∏(1+q_i)≥N+1 for balanced integer allocations summing to the budget. Each batch of q leaves at most q+1 intervals and balanced cuts achieve the limit, so induction and product maximization suffice. A star requires every edge since all surviving edges remain together.

## Evidence

On F70's two extension chains on six edits negate the triple split. The six unread costs form a path on seven equations. Zero singletons and grand cost one give budgets 6,4,3 for one through three waves. A comparison path gave 6,4,3, a five-edge star 5,5,5 and a five-cycle 5,4,4 by graph recursion and rational elimination at the threshold and below. The set family was enumerated by masks and tested by elimination. Over the binary field 12 generated systems × 12 budget and wave choices agreed with exhaustive reply search.

Sol proof_game independently derived the minimax recursion and one-wave duality, noted the promise distinction and proposed a selector example (review.md). No code handoff. Python 3.13.12, seed 71, python3.13 -B verify.py. Charged 8990 states and transitions under 105000 plus unused 65000 reserve. No timing or inference estimate. Manifest 71deaca82db8abac35c97639882ae514c72289d06ac9798897a64bf5b0785808. No source change. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 892dc615b001f893e6a7992b84385bfce26c6db97f27aae7d5a096b9b06c90ef, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can the graph obstruction be large with every disjoint split on a family of actual edit subsets enabled?
