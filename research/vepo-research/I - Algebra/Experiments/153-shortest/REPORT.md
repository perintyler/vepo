# Shortest scripts for exact flat tree transactions

Given a successful canonical guards.Plan with incomparable roots and
only exact input and output leaves at those roots, synthesize the
fewest atomic puts, deletes and moves with the same partial function.
Preserve failure on every rejected input, including unrelated leaves
under supposedly empty names. Do not observe intermediate states or
operation provenance. Primitives have the semantics in GUARDS.md.
A move preserves the entire typed value, empties its source and
requires a vacant destination after removal. No pure guard primitive
is available. A typed scratch constant is available. These assumptions
matter even when the net update is empty.

This starts from the canonicalization question in [Csirmaz and
Csirmaz, Theorem 4](https://arxiv.org/pdf/2302.09666). Here the
successful domain must remain exact, constants can be synthesized
directly, and atomic moves count as one operation.

## Formula

Partition the roots into deleted D, created A, occupied at both
ends B and vacant at both ends H. Let n,m count input and output
leaves. Match input slots to output slots when either the path or
the typed value agrees. Write M for maximum matching size.

The optimum number of primitives is

    n + m − M + |H| + e.

The exception e is one exactly when H is nonempty, D and A are empty
and the directed multigraph on typed values with arcs old(p)→new(p)
for p in B has no directed cycle. Include loops. Otherwise e is zero.

## Lower bound even with extra temporary names

The root uniqueness theorem of GUARDS.md forces every root to be
touched and every touched path to be at or below some root. Execute
on the accepted tree with just the required leaves. Follow tokens
through the execution. An occupied put continues one trajectory,
changing its value. A vacant put starts one. A move transports one
and a delete ends one. Each primitive belongs to one trajectory.
Each original token must participate since its exact input is tested.
Every H root must be occupied at some time since a successful first
touch there from vacancy must put or move a leaf there.

Charge each trajectory for its distinct H roots visited. A trajectory
from initial to final leaf visiting t such roots costs at least
t+1. When t is positive it must enter each and leave the last by
moves. When t is zero it still participates. If path and value both
differ, at least t+1 moves and a separate put are necessary. A
trajectory with only one endpoint costs at least t+1 by birth or
deletion and movement. One with neither endpoint costs at least
t+1 as well, by birth, deletion and at least t−1 moves for t>0.
Thus each endpoint contributes one, except a possible unit discount
for a compatible pair of endpoints on one trajectory. Those discounts
form a matching. Visits charge at least |H|, and any trajectory
without endpoints costs at least one extra.

If D and A are empty, matching all B to themselves is perfect.
Equality with the base bound requires perfect trajectory pairing.
Any move between distinct endpoint paths preserves value at equality,
and a trajectory returning to its path through H must use moves alone.
The affected endpoint permutation therefore has a value-preserving
cycle (possibly a loop), giving a cycle of the old-to-new value
arcs in reverse order. Without such a cycle one extra is necessary
when H is nonempty.

## Construction

Start the matching at all same-path pairs and augment from D. Both
copies of each B remain matched. By ordinary bipartite augmentation
this gives a maximum matching. Directed matched edges on paths form
routes from D through B to A and cycles on B. Replace cycles with
same-path puts. Execute routes backwards from the vacant end so each
destination is free. Use exact source guards. Unmatched D use deletes
and unmatched A use vacant puts. Each route saves one primitive
relative to touching each of its roots separately.

If H is nonempty, route one move through all H roots. A delete can
likewise move through them before removal, and a creation can start
there and move to its final position. Each uses exactly |H| extra
primitives. If only B and H are available, open a value cycle at
one B, move that leaf through H, use each next old value to fill
the preceding vacancy and return the parked leaf to the last vacancy.
Otherwise put a scratch leaf into the first H, move along H and
delete it, paying the extra one. All first touches demand exactly
the required inputs. The implementation recompiles the output and
checks canonical equality.

Example with modes as values. Starting with a:A and b:B and requiring
b:A and c:B, move b to c then a to b. Neither a direct matching
between deleted and created paths nor independent replacements
finds this two-operation route. By contrast, a:A→B and a vacant
guard at c need three operations if A differs from B. For A→A two
moves suffice via c.

## Evidence and limits

Run python3.13 -B -m unittest test_shortest. Call shortest(plan,
scratch) with a known available Leaf. The matching uses one augmenting
search per deleted path and implicit neighbor buckets. The prototype
returns a tuple of primitive plans for execution in sequence.

An independent breadth-first search tracked occupancy and touched
roots, using exact first-touch guards, on all one-to-three-root
inputs and sampled four-root inputs with two modes of one object.
It matched 1,953 targets over 64,736 transitions including 30
exceptional targets. The proof allows auxiliary names beyond this
finite oracle.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf all nine block sizes
recompiled exactly and reached the typed target. Per commit, no
primitives were eliminated from 1,756. Blocks of eight used 1,143,
blocks of 32 used 766 and the single transaction used 432. No
deleted-to-created route was available in these controls. The full
transaction has seven H roots and 425 final leaves. Its shortest
primitive script actually performed 439 leaf writes. Direct compiled
execution needs only 425 by separating guards and writes. A unit
primitive optimizer cannot stand in for a write-cost optimizer.

Comparable endpoints beneath roots, unknown input variables and
exposed intermediate states all need further analysis.

Sat Dec 19 20:29:11 UTC 2026 parent c4974f60a99510dc732b99814520b4a65d1fdafcb2eb203c3b54bab0030bb155 new f4151b263986b27aeac6c7cf7c95520340380d983dbea3d399b531fa36ab9a4b op 3364. Clean CLI MCP 2bb27f6. Verified 382 retained 3 additions modes bytes, sync lifted 0. Scoped vepo check passed fmt only with Cargo.lock advisory and 401 direct Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py panel.py here. Saved outputs matched. Sol shortest_review confirmed bound via alternative charging proof, costs unknown. Next shape-changing histories with forced root occupations.

Evidence manifest SHA-256 7eeaaeafe21fe298c0e62c1dad6394645db6898ee0e8b348ccf7be40ac0111bc.
