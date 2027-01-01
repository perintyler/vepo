# Minimum snapshot comparisons for an entire replay

Two replays start equal on a common known initial state. Each edge
has a trusted write frame covering both executions. Outside it both
preserve values. Inside it allow arbitrary replacements including
absence, independently on both sides. Keys are independent, for
example typed values on a fixed antichain of paths. A probe compares
two complete snapshots at one revision. We want equality everywhere,
hence substitution under any later observations of those snapshots.
Internal metadata, cost and unrecorded intermediate states need
separate arguments.

## A basis of discrepancies

Cut the revision tree at the incoming edges that may write a key.
Within each resulting component equality of that key is constant.
The component containing the initial state is known good. Every
other component must be hit by a probe. A miss permits changing one
side only on that component and restoring agreement at the next cut
on each branch. This also proves necessity on an adaptive all-equal
transcript. Thus the sufficient supports are exact, even allowing
transient faults. After deleting duplicates and strict supersets
the remaining family is canonical. For each minimal support, probing
its complement hits every other minimal support while missing that
one. Equivalently the complements of maximal noncovers recover the
minimal supports.

## Sparse tree algorithm

For unit probes take the top of an unhit component in descendant-first
order and charge it to that component. The charged components are
disjoint. If two intersect, their tops are comparable and the earlier
top lies in the later component, which would already be hit. Thus
the chosen points and disjoint witnesses certify the same optimum.
This uses the classic structure of [subtree intersection graphs,
Gavril 1974](https://www.math.u-szeged.hu/~hajnal/courses/PhD_Specialis/Gavril.pdf).
The contribution here is the frame reduction and a sparse implementation
without expanding the intersection graph or even the components.

In checkpoints.tree, the selected count gained during a DFS subtree
is the number of probes below its root before deciding on that root.
Maintain a cumulative blocked counter per key. Its gain during the
subtree before processing the root is the sum of selected counts in
the nearest strict descendant cut subtrees for that key. This holds
by induction because processing a cut replaces its descendants' gain
by the whole subtree count. Thus equality of gains detects an unhit
component with that top. Select once if needed, then replace gains
for every key cut there. Time and space are linear in nodes plus
frame incidences under constant expected dictionary operations.

## Varying probe prices

On a line, just before probing at i, each interval ending before i
needs a hit. Given a valid earlier prefix ending with probe j, the
gap is legal exactly when j reaches the maximum left endpoint of
those expired intervals. Include a fictitious probe at −1 and finish
at a zero-price sentinel. A row expires on the next reset of its key,
or at the end. Strict increases of that maximum record precisely the
inclusion-minimal intervals. The optimal cost ending at i is its price
plus the minimum prior cost in this sliding window. checkpoints.line
uses a monotone deque, removing a more expensive earlier candidate
when a later candidate dominates it. Each position enters and leaves
at most once, giving the same linear bound. Store predecessors for
the actual schedule.

On trees positive integer prices already give NP-hardness. Reduce
coverable [Set Cover](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf)
with m sets to an initial root, its child c and branches c→v_j→d_j.
Reset all element keys at c. For key i reset again on the edge into
d_j if set j contains i and into v_j otherwise. One more key resets
only into each d_j, forcing all tips. Every noninitial component
except those topped at c is now covered. A component at c contains
exactly c and the set vertices that cover its element. Price c at
m+1 and every other probe at one. An optimum avoids c and costs m
plus minimum cover size. This holds with a common frame on both sides.

## Checks

Use python3.13 -B -m unittest test_checkpoints here. Arrays use
zero-based revisions with parents earlier than children, and −1
denotes the known initial state. A small oracle compared 946,313
probe sets across 32,965 trees, including 561 weighted lines. It
also tested 4,546 discrepancy patterns.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf use each first-parent
diff as the allowed frame. The independent full baseline fetched
249 typed snapshots with 32,083 leaf records. A separate selective
replay actually fetched 172 with 21,598 records and passed. The
linear optimizer minimized calls then rows. Pricing a call at one
plus rows produced the same schedule. There were 175 irredundant
supports including 151 singletons. The disjoint packing had 172
witnesses of which 171 ended before the final revision. Grouping
diffs into eight-job blocks instead and observing block ends only
left 31 required checks at 32 boundaries.

These are conditional minima for frame-only evidence. The script
guards index mutations by frame membership and relies on accurate
Git diffs and confinement. A single undeclared write can evade the
argument. An unchecked overwrite can hide a temporary error, whereas
trusted old-value tests supply additional evidence. The latter may
make many more snapshot comparisons redundant. No savings in the
number of diffs or index mutations are implied.

Sat Dec 19 19:53:05 UTC 2026 parent f01bf6fe2da8eab038e5ad486819f656b84de29eda2120d7507f920aa341e0bd new 7cb0269fbb749b0bd632e6eeb0a3ded05e0f870d467c401760ea9bf99094614c op 3348. Clean CLI MCP 2bb27f6 sync lifted 0, verified 352 retained and 3 additions bytes modes. Scoped vepo check passed fmt only host lockfile advisory, 371 direct Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Both saved outputs matched. Panel pilot through block controls. Predicted additional injection line checked by saved execution. All 172 mutated raw histories diverged only at their own packed point among selected points, 212 mismatching revisions total. Sol checkpoints_review confirmed greedy, supplied hardness construction. Costs unknown. Next joint guard and snapshot optimization.

Evidence manifest SHA-256 bbb7f57d78af339a976e1cc31998e318880b3302a4f5de3a0ae43528b3c167a2.
