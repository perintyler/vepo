# Exact optimization of guarded batches

For three or four checkpoint phases, splitguard.splitguard(costs, pairs)
takes integer price rows and triples (i,j,w) imposing x_i≤x_j and
charging nonnegative integer w if x_i<x_j. Require topological indices
i<j. Repeated triples are allowed. It returns one minimum schedule.
A node budget raises OverflowError if exhausted. Run python3.13 -B -m
unittest test_splitguard in this directory.

Recall CURVATURE.md. With globally prefix-incomparable path names and
the same chronological touch sequence on each path, every stable
phase sort preserves the normalized partial tree function of whole
guarded jobs. Composing each phase separately needs one guard root
per touched path plus one per strict split of successive touches of
that path. Parallel pairs count multiplicity. This makes the cost
of checking a composed phase a direct target for optimization. Any
future observation of the atomic result is preserved. A continuation
inspecting author identities or intermediate states needs another model.

## A conditional cut bound

Use two contiguous groups, early and late. At h=3 these are {0} and
{1,2}, at h=4 they are {0,1} and {2,3}. Early jobs form a predecessor
ideal. Let L be the jobs already fixed early and R the jobs fixed
late. Propagate to all predecessors of L and successors of R. Let U
contain the rest. No edge can go backwards between L,U,R.

Construct a binary variable per job. On L and R it selects the phase
within the group. Duplicate a singleton phase at zero additional cost.
On U it selects only the group and pays the cheapest unary price within
it. Within each of L, U, R require nondecreasing bits and charge w
times the difference in bits on each edge, except within a singleton
phase where there is no charge. Across the sets charge as follows.

| Edge | Price |
|---|---:|
| L to R | w |
| L to u in U | w times bit(u) |
| u in U to R | w times (1−bit(u)) |

All these terms are unary plus implications. One maximum closure
solves the three disjoint binary problems. Any legal schedule projects
to a feasible bit vector using bit zero on singleton groups. Its
projected cost can only drop, since the unknown jobs can pay cheaper
unaries and an edge touching U counts only a group change. Therefore
the closure price is a lower bound even with negative unary costs.
It is exact if U is empty. At any node take the minimizing groups
from the cut and resolve once with every group fixed. All groups obey
precedence, so this yields a feasible upper bound.

Prune at a lower bound at least the incumbent. Otherwise branch on
a free job with maximum product of free predecessor and successor
counts including itself. Try the cut's preferred side first. The two
children partition all completions, each making progress. The full
tree has one leaf per ideal and at most twice that many nodes.
Costs and feasible completion are exact at leaves. This proves
optimality by induction. Worst-case exponential growth is expected
given three-pin hardness. Bounds certify the value of one witness,
without enumerating ties.

This is a specialization of the general strategy of
[branch and bound for acyclic partitioning](https://doi.org/10.1016/j.cor.2013.08.013).
Here phases are named and can be empty, with unary displacement prices
and no balance constraints. The particular lower bound uses the
two-label structure on each side and the order already present in
the guarded history. A price lower bound of zero can be too low even
for two jobs. With four phases, rows (0,5,9,9) and (5,0,9,9) and
one edge of weight two, the root only sees that both jobs prefer early.
The true price is two.

## Evidence

Exhaustive evaluation of 935,362 candidate vectors across 1,400 seeded
problems agreed. Root bounds were strict in 564 cases. For the Git
history d6036f206787580a4b0f6d8548b43e1579589ecf the 249 jobs on
432 paths have 774 distinct pairs with total weight 1,324. There are
710,848 ideals, from 44,428 in the 245-job component and four isolated
jobs. Count by conditioning on one job as in the search, memoizing the
remaining induced poset and multiplying disconnected counts.

Use absolute displacement from floor(hi/249) plus strict splits.

| Phases | Root bound | Optimum | Nodes | Pruned | Closures | Displacement | Guard roots | Writes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 54 | 134 | 45 | 23 | 67 | 0 | 566 | 559 |
| 4 | 70 | 175 | 2,825 | 1,413 | 4,237 | 120 | 487 | 480 |

A rival pivot prioritizing weight of incident within-group splits
visited 65 and 2,851 nodes. Both found the same prices. Both winning
schedules in the table passed typed index execution and equality of the
composed normalized guard plan. At three phases the reference itself
wins. At four the reference price was 199. The witness saves 144 guard
roots and 151 writes at 120 units of displacement. Value checks drop
from 199 to 55, shape checks stay at 1,612, and parts processed while
folding rise from 33,839 to 34,918. The linear price witness in
CURVATURE.md had split objective 180 with 61 displacement. No phase
load balance or minimum occupancy is guaranteed. No claim of net
runtime or human effort saved. The 4,237 closures themselves motivate
a cheaper certificate for others to verify.

## Reproduction

Sat Dec 19 18:39:22 UTC 2026 from 3d7a1ecd780ad589e81b328e6531e07569fff1876f3c61500606de431d4ecd33 to 5ff0888c10274d314703dd84eda4098ebb0b7b2100a947c3425b8d97bbafcada op 3319. Clean CLI and MCP 2bb27f6
in Slot 19. From saved Slot set PYTHONPATH to absolute paths of
research/delta-algebra and this experiment in order. Run python3.13
-B -P on oracle.py, size.py and panel.py in this experiment. Saved replay
matched byte for byte. A pilot using first.py (identical to saved
splitguard.py) with probe.py produced probe.txt. Substitute slack
as the import in that driver to replay slack.py and slack.txt.
Panel output gives phase count, optimum, visited and pruned nodes, cut
count, root bound, displacement, split count, guard roots and operation
counters followed by the actual witness string. Sol phase_ideals supplied
a different dual relaxation for independent study. Cost unknown. No
independent implementation audit here.

Guarded edit plus explicit sync and immutable reads verified 296 retained
and three additional paths, contents and modes. CHECK_CHANGED_FILES scoped
vepo check ran fmt only with lockfile advisory. Direct selection passed
309 tests. No Rust behavioral tests this gate. Next try certifying the
same schedules with additive prices in one independent check.

Evidence manifest SHA-256 0b95cbbbe0c0fa8fb319d93d9c2284d6df6da2469dc04eaf4ab179e58bc48adf.
