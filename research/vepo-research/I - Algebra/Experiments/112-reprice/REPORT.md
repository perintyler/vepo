# Buy the comparisons once, change one price forever

Fix a CHOOSE.md circuit and two layouts with the physical aliasing of
SURGERY.md. Tokens support equality over an unbounded alphabet. Permit
arbitrary fillings. Before seeing any tokens or prices, select a fixed set
of pairs of physical positions. After observing the equalities answer
the cheapest failing mask (or None) for every integer price of one named
choice, with other costs fixed. Ties favor smaller mask integers in the
original key order. All other computation on the comparison results is
free. The algorithm minimizes the number of such comparisons.

Use compile_price, call graph.answers(equal) where equal takes physical
indices, and retain that pair of answers for lookup(answers, price).
The answers remain valid while the tokens stay fixed.

## Reduction to two observations

Use prices plus and minus one more than the sum of absolute fixed costs.
At the low price every enabled mask beats every disabled one, and at
the high price the reverse holds. Within each group the order is invariant.
Thus the best failing mask in every group containing failures occurs
in one of these two answers. Recompute their prices and break ties.
Both extreme requests are legal, so there is no loss in either direction.

More generally take any two valid surgery.Index instances on the same
physical positions. For each index form a chain of partitions, starting
with singletons and joining the endpoints of all edges at each rank in
one batch. The first length failure, if present, is a fixed fallback.

**Necessary and sufficient condition.** Every block at every prefix of
each chain must induce a connected graph on the selected pairs.
Connectivity inside the block lets us decide constancy, hence whether
any mask in the prefix failed. For necessity, give every block of one
prefix its own distinct constant symbol. If one induced graph is
disconnected, change the symbol in one connected component of it to a
fresh one. Every observed equality remains unchanged. One input passes
through this rank and the other fails by it, contradicting correctness
even with arbitrary decoding. Paths through outsiders cannot help.

## Two graphic matroids

At a merge of several children form a graph on these children. A physical
pair first joined here supplies an edge between its two children. Retain
parallel edges and ignore pairs never joined (loops in the matroid).
These local graphs have disjoint vertex IDs. By induction, once every
child is connected the new block is connected exactly when its child
graph is. Thus sufficient sets contain a basis of this direct sum of
graphic matroids. Splitting a simultaneous merge into binary decisions
can impose extra constraints.

Let r and s be the two ranks. The minimum is r+s-k for k the largest
common independent set size. Any solution contains two bases, whose
intersection has size at most k. Conversely extend a maximum common
independent set separately to two bases. Their union attains the bound.
Use each comparison once and return the earliest unequal edge in each
basis with its own merge rank, or its fixed fallback.

This uses classical cardinality matroid intersection. See
[Chekuri and Quanrud, section 2](https://chekuri.cs.illinois.edu/papers/matroid-intersection-approx-soda.pdf)
and [Goemans on shortest augmentations](https://math.mit.edu/~goemans/18453S17/matroid-intersect-notes.pdf).
The contribution here is the exact characterization of the observations
for repricing and their reduction to those algorithms.

On the common nonloops E, start with a greedy common forest favoring
the original paths. Free insertions on the first side are sources, on
the second side sinks. For each blocked insertion draw arcs to the
removable edges on its second forest path, and from the removable edges
on its first path. Omitted arcs enter sources or leave sinks. Toggle
a shortest source to sink path until none exists. The standard shortest
augmentation theorem preserves independence. For the final reachable
set Z, first-side edges outside Z are spanned by selected edges outside
Z, since otherwise a source or an exchange would reach them. Second-side
edges in Z are spanned by selected edges in Z by the reverse argument.
Thus rank1(E minus Z) + rank2(Z) equals k and bounds every competitor.
The implementation checks this dual bound and both basis sizes.
With n positions it can materialize quadratic pair tables and O(n cubed)
exchange arcs per pass, with at most n augmentations. This is a probe
optimum with potentially substantial planning overhead.

## Update cost can conflict with size

For binary merges a common independent set is a matching between
merges. Take chains growing from position 0 by adding 1 through n-1
in opposite orders. Every pair of positive positions i < j maps to
merge j on the first side and i on the second. Only pairs with 0 map
to equal indices. A perfect matching must be diagonal by summing the
indices, so the unique n-1 solution is the star. For n at least three,
the perimeter cycle in numeric order costs one extra comparison and
has degree two. Both chains can arise from one-hot masks comparing
position 0 to each leaf, in two different orders. For arbitrary orders
the union of the two original paths always has degree at most four.
A square grid of side m with one order requiring rows and the other
columns needs at least 2m(m-1) edges since none can be shared. For
m > 4 the average degree exceeds three. These examples concern general
pairs of orders. No adaptive or update optimum is claimed.

The star obstruction itself already applies to one variable price.
Use a circuit choosing exactly one of two lists of leaf indicators,
one indicator per leaf in each list, and enabling the priced bit exactly
for the second list. Compare the constant center with the concatenation
of the selected leaves using storage aliases. Fixed costs in each list
increase in its desired order. At each extreme the preferred list runs
first and covers all leaves, so the other list can never fail first.

## Evidence and replay

Sat Dec 19 17:29:46 UTC 2026 experiment 112, Algebra Slot 19, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6.
Parent e4a91cd040cbdbe121d2691b9c84b0b7668cddc0d33ca6e55bd3271b798a48b5. Saved 1f42c45ce9b2858e5703e81d969adc70d87afc186a35b652363107cd09f953a2 op 3291.
Guarded batch and Slot sync. MCP digests match. Audited 257 paths including
254 retained against parent. Vepo check scoped to these three files
passed fmt only with lock warning. Direct Python 3.13 tests passed 248.
From Slot use python3.13 -B -P on oracle.py and panel.py from run folder
with PYTHONPATH research/delta-algebra then experiment folders 62-series,
50-anchors and 66-discover as in 87. Both exact saved replays matched.

Enumerated all chains including empty through four positions. For each of
4166 ordered chain pairs compared the optimum against a table of identical
query transcripts implying identical answers on all equality types,
covering 262666 candidate subsets and 61770 decoded fillings. Improved over
path union in 2274 pairs. For 500 seed-112 aliased layouts enumerated
legal masks on the sampled content and checked 20500 price answers.
286 changed winners and 33 had no failures.

The pinned Git panel supplied 71 adjacent versions transformed into split
and reversal comparisons at exact half weight rounded down. Synthetic
price change on first choice. Checked extremes, zero and original,
568 lookups total against independent runs of 96, possibly repeated prices.
Split used 5056 physical comparisons, equal to path union. Reversal used
6758 against 7869 deduplicated path comparisons or 13234 separate at
extremes. Improved 31 files. Count includes no planning work. Materialized
243984 common pairs in reversal. Even after favoring path edges in greedy
initialization, peak degree was 12 vs 123 in pilot and at most four for
path union. Pilot edges counter mixed baseline and shared work, eq counts
actual comparisons. Retained original source and outputs.
Fresh Sol reprice checked direct sum and star, with necessary outside
symbol qualification in validator.md. Costs unknown. Next test the
tractability boundary with two priced names.

Evidence manifest SHA-256 21dd03d52b7071a9740751e5fc4c954b695ace0bca4b9c54008d533315b8decb.
