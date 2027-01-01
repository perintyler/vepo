# One wave of inspections using the fewest owners

In DIRECTED.md make ranks, graph, statuses and invalidations public.
Each test has one owner who can perform it. Everyone runs the same
deterministic planner. Count requested results (one public bit each)
and distinct contacted owners, ignoring network framing, computation
and delay. Minimize worst-case probes now and then minimize contacts
among simultaneous plans with that many probes. This is a local
objective. Ties can affect later edits.

## The assignment problem

Let K be the positive maximum of signed prefix debts, or zero.
For j from 1 to K put a deadline at the earliest rank with debt
at least j. Each unknown has an exposure rank, its first uncovered
prefix, possibly infinity. A simultaneous plan of K tests succeeds
iff they can be bijectively assigned to the K deadlines with exposure
no later than assigned deadline. Indeed on passing replies each
selected test subtracts one from every debt starting at its exposure.
The resulting prefix requirements are equivalent to sorted matching.
Other replies can only help. Even in an adaptive decision tree the
all-pass branch has these constraints. In particular a single wave
always suffices for the worst-case optimum, and the minimum number
of owners on that branch is also a worst-case lower bound. Sequential
strategies can save actual probes after early failures.

## Algorithms

For a selected pool of owners, take the earliest K exposures among
them and check the sorted deadlines. Enumerate owner subsets in
increasing size when their number is small. At K=2 just test each
owner's first two eligible entries, otherwise use the global earliest
two if no one can handle both. With K=1 any feasible choice suffices.

Alternatively process owners in order and keep minimum cost for
each subset of unfilled deadlines. Skip the owner or pay one and
pack its tests in exposure order into the earliest eligible openings.
This deterministic transition suffices. In any completion one can
force the current test into its earliest compatible remaining slot.
If already assigned later, move the displaced occupant there since
the later deadline is no stricter. If unused, drop the displaced test.
Neither change needs a new owner. Apply the exchange repeatedly.
Owners.plan therefore gives an exact algorithm in time polynomial
in the input times 2^min(K,number of owners), using the cheaper
parameter. The implementation rebuilds the sorted candidate list
when planning and does not preserve the logarithmic update cost
of DIRECTED.md.

For independent verification matching_counts computes all counts
of labeled deadline assignments by owner count. For each subset of
allowed deadlines count partial injections within each owner's row.
When adding a deadline with m eligible tests, an assignment using
q−1 earlier slots has m−q+1 free choices to reach q, since eligibility
is nested. It can also skip the deadline. Multiply the row generating
polynomials tracking total assigned slots and owners used. Different
owners may collide. Keep the coefficient for K assigned slots and
sum over allowed subsets with sign (−1)^(K−subset size). Inclusion
and exclusion cancel all terms missing any deadline. The survivors
are bijections. This costs 2^K times polynomial work and polynomial
space including the integer counts. Compare [Björklund, Husfeldt and
Koivisto on set partitioning](https://www.cs.helsinki.fi/u/mkhkoivi/publications/sicomp-200Y.pdf).
Here the nested eligibility within an owner permits a polynomial row
count even when the family of assignments is implicit.

## Hardness

Even for singleton resets, deciding feasibility with at most k owners
is NP-complete. Verify a proposed set by sorted matching. Reduce from
[Set Cover](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf)
with m elements, J sets and 1 ≤ k < J. One may add a dummy empty set.
Let L=J+1. At each element rank c=1,...,m owner j has cumulatively
Lc+[c in set j] pending tests. At the final sentinel m+1 this is
L(m+1). Supply known failed singleton tests so cumulative pending
minus failures equals kLc+1 at element ranks and kL(m+1) at the
sentinel. Each cumulative failure increase is at least (J−k)L−J,
so the construction is feasible, with polynomial size. Independent
Sol owners supplied the scaled baseline fixing the original unit
proposal, whose failure counts could decrease.

The optimum number of probes is K=kL(m+1). Thus at most k owners
requires exactly k and every pending test they have. At each element
prefix the extra unit requires some chosen owner containing that
element. Conversely pad any cover to k sets and take all those tests.

## Use and limits

Call announce for each declared invalidation in a batch without
intervening observations. Then parallel passes one ordered tuple
to a callback returning corresponding booleans, and reports the
earliest failed rank or None. Starting safe, a batch of d edits
raises every debt by at most 2d, so at most 2d tests suffice. No
prediction of changes or replies is required. The result minimizes
neither total history cost nor cost on a favorable reply vector.

## Evidence

Sat Dec 19 16:52:34 UTC 2026 Slot 19 op 3274 dd75586ebb86dab0ef9605cdac6387554efa3940d68b2e28917e493f5c4dd699 parent e4c2ab9308c42f2c02a8ec02ebcce484af93f96bd2ac2a407d13252db148a3a4. Synced 233 retained and three new paths. Scoped vepo check ran fmt only with lock advisory, 218 direct tests passed. Usage at 52 guarded edits, one earlier missing read and no bypasses. Sol owners corrected the initial reduction. Seeded and exhaustive replay from Slot with python3.13 -B -P on oracle.py cover.py panel.py with research/delta-algebra then 87 providers on PYTHONPATH. Saved outputs matched byte for byte.

All 9,021 cases and 36,084 plan checks matched 99 optimality for probes, and optimized methods attained minimum contacts by complete subset enumeration. Counted 35,835 labeled matchings against permutations. Contacts 12,401 versus 12,413 earliest. Reduction matched all 787 cases on set families through three items with 1≤k<J, including 643 positive.

Git 96 layouts d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 blob reads 48,886,358 bytes, 71 cases per variant, four simulated sites with shared metadata. Full scans checked every step. Below counts include setup. Earliest contacts computed in the same current states as optimized plans. Sequential 103 runs its own trajectory, so changing tie choices and adaptivity both affect counts. Actual one-wave probes also count logical reply bits. No network or wall-clock measurements.

| Variant and owners | Edit width | Optimized contacts | Earliest contacts | Eager probes | One wave probes | Sequential probes |
|---|---:|---:|---:|---:|---:|---:|
| Split, either | 1 | 20508 | 20508 | 25280 | 25280 | 25280 |
| Split, either | 8 | 10704 | 10704 | 25272 | 25272 | 20245 |
| Reversed, components | 1 | 9030 | 11169 | 33085 | 20628 | 22439 |
| Reversed, components | 8 | 2265 | 4512 | 32179 | 21915 | 21951 |
| Reversed, stride | 1 | 9979 | 12523 | 33085 | 19709 | 22439 |
| Reversed, stride | 8 | 3147 | 5297 | 32179 | 21037 | 21951 |

Widths one and eight ran 21,219 and 2,763 decisions per cell. Split batches show that a single round can waste actual inspections even when optimal in the worst case. A public graph makes coordination cheaper at a cost in replicated state and planning. Next 106 studies optimizing a known sequence instead of a single decision.

Evidence manifest SHA-256 620b0638f8813ab22073fb5da89a69f7d16f991b69f07968610d6e408143e87d.
