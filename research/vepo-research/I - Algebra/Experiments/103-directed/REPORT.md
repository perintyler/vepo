# Exact ranked repair by directed leaf tests

Use the independent inspection game of FOOTPRINTS.md. There are n
pass/fail tests with integer ranks, any ties, and each declared reset
invalidates zero, one or two of them. After each announced reset the
inspector may read at most two current results and must report the
earliest failing rank, or success. No bound on the number of turns.
The operator below solves the minimum worst-case inspections required
**now** to give that answer and sustain the future budget. It applies
at initialization, after a reset or to a partially known state.

## Formula

For each complete rank prefix P form the simple graph of declared
pairs with both endpoints in P. Known failures F and unknown tests U
in the following counts are restricted to P. All others pass.

* I counts isolated failures. Count a failure touched by no declared
  reset anywhere as n+1 instead of one. It permanently settles P.
* Direct an arrow from each failed degree-one vertex to its sole
  neighbor if the failure rank is at most the neighbor rank.
  Let L be the set of underlying edges and W their union. Count a
  mutual pair only once.

Define the signed debt D(P) = |U ∪ W| − 2|L| − I. The optimum is
the maximum of zero and all these debts. To repair, inspect a pending
test at the earliest prefix where it lies outside W, repeating while
the maximum is positive. Inspecting arbitrarily by original rank can
waste work. The direction condition repairs the broken projection
of PAIRS.md. It matters even on paths.

## Necessity

Suppose some debt is positive after the inspector stops. Fix that
prefix. Keep returning pass. Every isolated failed vertex there can
be reset by a singleton or a crossing edge since permanent failures
exclude positive debt. Do this first. Each reset adds one unknown
and removes one isolated credit. Next invalidate edges of L, each
of which removes exactly that edge from L. Its endpoints become
unknown so the union size is unchanged. Thus either kind of reset
raises debt by two before inspection. Queries can reduce it at most
two. The graph is fixed and removing failures creates no arrows.

Now at least one unknown remains and every remaining failure has
an internal neighbor. With two or more unknowns, any internal reset
hitting a failure leaves an unknown even after two queries. With
only one unknown u, either the answer is already uncertain or some
failed vertex has rank at most that of u. Choose an internal edge
from that vertex avoiding u. This is possible because otherwise
it would point at u. Again one unknown survives. Each step removes
a failure. Eventually no failure remains in P and at least one bit
there is unresolved, so the answer cannot be known. Each inspection
now under passing replies can reduce the selected debt by at most
one. This proves the minimax lower bound.

## Sufficiency and choice of queries

For fixed F an unknown u can be covered only by a failed leaf
pointing at u. All potential sources are already in the prefix at
which u appears. An arrow to u can subsequently disappear when a
second neighbor arrives, but can never reappear. The uncovered
unknown sets therefore grow monotonically with the prefix. Positive
debt requires some uncovered unknown since |W| ≤ 2|L|. Inspecting
one with earliest entry reduces every positive debt by at least one.
A passing reply suffices. A newly learned failure can only help,
as adding an edge to L adds at most two vertices to W.

Nonpositive debts force the current answer. Otherwise the prefix
through the first unknown before any failure would violate the bound.
On a reset intersect its footprint with each prefix. If no isolated
failure or arrow disappears, the union size grows by at most two.
A lost isolated credit means exactly one vertex is reset in that
prefix, adding at most one unknown. If an arrow disappears the reset
there is contained in its underlying edge, and no second distinct
edge can disappear. The union cannot grow and two credits are lost.
Consequently every debt rises by at most two, proving the continuing
budget. Independent Sol directed supplied both an adversarial proof
and a separate sufficiency argument by swapping one endpoint probe.

## Index

For each vertex v store the first two neighbor ranks with multiplicity
and infinity for missing neighbors. Its failure contributes one
negative interval starting at its own rank. Isolation persists up to
the first neighbor. If that neighbor x is unique earliest and no
earlier than v, the credit continues while the arrow v to x exists,
up to the second neighbor. Otherwise the interval ends at the first
neighbor, or is empty if the first is already present. Permanent
failures use the larger weight above.

Each unknown contributes +1 from its rank onward. Each known target
x contributes +1 while any incoming arrow exists, from its rank up
to the maximum active expiration. This accounts for W exactly.
In a star of k arrows, the k source credits minus one for a known
center give k−1 units of slack. For an unknown center the unknown
charge itself replaces that unit. A mutual pair has two credits and
two known targets and cancels. This derives the interval sum even
when many stars change at the same rank.

The segment tree of first differences stores sum and maximum prefix
sum. Each vertex has at most one possible target, so toggling a
status changes a constant number of intervals. Separate maximum trees
maintain incoming expirations. Minimum trees track the first failure
and earliest uncovered entry. For m input incidences plus declarations
the index takes O(n+m) space, O(m+n log(n+1)) construction and
O(log(n+1)) work per reset including up to two queries, apart from
the callback cost, with ordinary expected dictionary bounds. Initial
repair may require n queries. To enumerate individually forgettable
passes in O(n), scan for the last zero debt. A passing test can be
forgotten iff its uncovered entry is later than that prefix.

[Das et al.](https://doi.org/10.4230/LIPIcs.ISAAC.2021.61) maintain
formula answers on announced flips. Here values after a reset cost
queries. The segment trees use standard associative summaries. The
substantive claim is the exact reduction of infinite adversarial
interrogation to nested prefix debts. For actual equality paths of
SURGERY.md this gives a sufficient policy. The minimax lower bound
assumes independently resettable bits and need not hold for correlated
token comparisons or algorithms comparing arbitrary positions.

## Evidence

Sat Dec 19 16:42:32 UTC 2026 Slot 19 op 3270 db7c699173078931cc7eca394189e035ae9b81e1bc5ac4d2fff74d95a6fe17bc parent 30b056c78e1644811977aae7d72041bceeed60449e17f0d261212f321f3048dc. Synced 227 retained and three new paths, scoped vepo check ran fmt only with host lock advisory, 210 direct tests passed. Usage at 50 guarded batch edits, still one earlier missing read and zero bypasses. Upstream was last verified clean 2bb27f6 at 16:22 UTC.

Replay probe.py, oracle.py and panel.py with python3.13 -B -P from Slot, research/delta-algebra before providers from 87 on PYTHONPATH. Oracle and panel saved replays matched byte for byte. Sol directed independently proved edge-only viability with touchable vertices. The registered ranked formula matched 2,537,451 states vs 99 (through exhaustive four-test no-isolate graphs, bounded ordered five-test enumeration plus seeded cases). The dynamic implementation matched minimum cost on 93,783 states of 639 systems including all simple graphs through four with sorted tie patterns plus seeded cases with singleton footprints, permanent failures and arbitrary ranks. 399,813 reply vectors and 19,170 steps verified, including individual safe deferrals against 102 on fully known states and against 99 after partial repairs. The static linear sweep proposed for one unknown was superseded by the logarithmic dynamic approach. With sorted ranks and initialized trees, enumerating forgettable passes is linear. No generalization to larger reset sets inferred.

Git d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 blobs 48,886,358 bytes, 71 cases per variant, all 42,296 synthetic point updates with full scans for truth. On equivalent split, 5,056 setup and 20,224 update queries, identical to 98, plus 70,784 difference-leaf changes. On reversal 4,550 setup plus 17,889 update queries vs uniform 6,617 plus 26,468, saving 10,646 probes across all 71 improved cases. 96,162 difference-leaf changes. Of 409 passed tests on initial reversed states 360 individually forgettable with 6,208 known failures. Counts do not establish net speed. Different valid policies can differ on actual outcomes even when minimax costs agree. Experiment 104 studies communicating the additive signed debts between disjoint owners.

Evidence manifest SHA-256 bfa5b02700d69ca4b7bc7284cd744357a0b8161d4ac435d230d65ef3874bb9b9.
