# Agreement that survives lost comparison records

In CONSORTIUM.md allow any r−1 individual passing comparison records
to be lost. Edges are undirected and repetitions count as separate
records. A sufficient schedule must remain sufficient after any such
losses. This covers missing evidence, excluding false claims, collusion
and correlated machine outages.

## Exact continuation law

Every nontrivial cut of the author set must have at least r crossing
records in each lifetime. Otherwise erase those records and change
one side on that key. Conversely at least one crossing survives
every cut, proving connectivity. For one open lifetime, retain each
cut count clipped at r. Concatenation adds and clips again, so this
is sufficient. It is also necessary for arbitrary appended tests.
If counts differ on a cut, fill both sides internally with r copies
of spanning trees. Add just enough crossing records for the larger
count to reach r. This distinguishes the two histories. The law
lifts per live key as in EVIDENCE.md by testing one key on reset,
then saturating the rest. A key with known agreement starts saturated.

## Exactly when contraction suffices

Contract vertices that no cut of size below r separates. This is
an equivalence by intersecting the two-part equivalences of those
cuts. Keep multiedges, deleting loops. All cuts splitting a class
were saturated, all other cuts retain their counts. Thus the labeled
classes and quotient always suffice. The converse holds for r≤3
and fails for every r≥4.

For r≤3 every distinct pair of quotient vertices is separated by a
cut of size at most two. Three internally disjoint paths between the
same endpoints are impossible. Therefore each component is a cactus.
Indeed a cycle with an additional path joining distinct cycle vertices
through its exterior gives three such paths. This also rules out two
different cycles sharing an edge. Parallel pairs are length-two cycles.

Zero cuts identify connected components. Within each, restrict the
cuts, discarding duplicates and taking the minimum representative
weight. Retain single-edge cuts and two-edge cuts except symmetric
differences of two single-edge cuts. The former are exactly bridges.
Any cut intersects a cycle evenly, so the retained two-edge cuts
correspond precisely to pairs of edges of one cycle. Each pair
defines one split since the cycle has only trees of attached blocks.
At r=2 the quotient is a forest, and at r=1 no edges remain.

For a pair u,v count the retained splits separating them. This
distance adds along the unique route through successive blocks.
Each bridge contributes one. A cycle of length m traversed between
points j edges apart contributes j(m−j), by choosing one crossing
edge from each arc. Within a cycle the triangle inequality is strict
on distinct triples, since some split separates any given third
vertex from both others. Thus u,v share a block exactly when no
third vertex attains equality in the triangle inequality. For such
a pair the other vertices of their block are their common neighbors
in this relation, since distinct blocks meet only at articulation
vertices and form a tree of blocks. In a block of size m, adjacency
is precisely distance m−1. At size two a bridge split distinguishes
a bridge from two parallel edges. This reconstructs the quotient
from the clipped counts alone.

For r≥4 put q=r−1. Take distinct labeled bipartitions of 2q authors
into equal parts and use the complete bipartite graphs across them.
Singleton cuts have size q and prevent all contractions. A smaller
side of size s from 2 through q cuts at least

    sq − s²/2 ≥ 2q−2 ≥ r

edges. All labeled clipped counts therefore agree although edges
differ. In particular the ambiguity needs no parallel edges.

## Keeping all recent intervals

Apply the [sparse forest certificate principle](https://people.csail.mit.edu/karger/Papers/stcut-journal.pdf)
in descending timestamp order. Give each edge to the first of r
forests that can accept it without a cycle. Any discarded edge has
a path in each forest at least as recent as the edge. Hence in
every time suffix every cut losing an edge retains r distinct
crossings. At most r(k−1) stored edges preserve every suffix signature.
Repeat on the retained set plus each new batch, since clipped
signatures compose. cutnet.check tests only minimal windows as in
CONSORTIUM.md. The reference enumerates cuts and is intended for
small k. The forest compression itself needs no enumeration.

## Evidence

Run python3.13 -B -m unittest test_cutnet here. In 15,360 small
multigraph and threshold combinations the reconstruction matched
the contracted graph, with the general negative examples checked at
thresholds four through seven. Another 11,520 time windows matched
the sparse certificate, plus checks after incremental insertion.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf the four engines
from CONSORTIUM.md checked all six pairs at 172 selected times,
1,032 actual comparisons over 129,768 pairwise leaf rows. Taking
subsets gives the following exact unit-price optima.

| Missing records tolerated | Network at each time | Total comparisons |
| ---: | --- | ---: |
| 0 | Path | 516 |
| 1 | Four-cycle | 688 |
| 2 | Complete | 1032 |

The 172 disjoint lifetime witnesses each require connectivity and
minimum degree r, hence at least max(3,2r) records. The networks
meet that lower bound. The full cut checker confirmed each guarantee,
and deleting the r incident records at one endpoint of the first
checkpoint broke ordinary connectivity in each case.

Sat Dec 19 20:25:36 UTC 2026 parent a8f5d93dc0b020d91cd29bbd408c14c4be5132e5c3b74223a2deb7541ecbe790 new c4974f60a99510dc732b99814520b4a65d1fdafcb2eb203c3b54bab0030bb155 op 3363 clean CLI MCP 2bb27f6. Sync lifted 0. Verified 379 retained 3 added bytes modes. Scoped vepo check passed fmt only with host Cargo.lock advisory. 398 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here with literal.py copied from 146. Both saved outputs matched. Independent Sol cutnet_review supplied metric reconstruction. Costs unknown. Next optimize actual primitive sequences for exact guarded tree plans.

Evidence manifest SHA-256 cfa20ba6220e74a963db5103018f3fcb61397d491bed83e5b79b0f100cc2112c.
