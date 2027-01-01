# A finite optimizer for exact guarded tree transformations

Given any nonfailing canonical plan from GUARDS.md with **exact typed**
input and output constants, minimize the number of atomic puts, deletes
and moves preserving the entire partial function. Competing scripts
may use arbitrary extra names and guard kinds. Input and output trees
can have arbitrary depth and need not have the same shape. Assume
one usable scratch constant. Only atomic success or failure and the
resulting tree are observable.

BARRIERS.md gives an NP-hard subfamily. Here the general problem has
a finite exact reduction and a fixed-parameter algorithm in the
number of roots. This extends the exact-domain canonicalization of
GUARDS.md and the [filesystem command model of Csirmaz and Csirmaz](https://arxiv.org/pdf/2302.09666)
to shortest synthesis with atomic moves.

## Service events

Require one departure per input leaf and one arrival per final leaf.
For each root absent **as a leaf** at both endpoints, add an arrival
then a strict departure at that root, with one common value for this
temporary occupation. Different roots may use different values.
Order input departures under that root weakly before its arrival
and output arrivals weakly after its departure. For any other root
all input departures weakly precede all output arrivals there.
A step can pair one departure with one arrival, either as a move
of the same value to a distinct path or as a put on one path with
any replacement value. Strict order cannot tie and unrelated events
need separate steps unless paired.

**Theorem.** Shortest length equals the event count minus the largest
number of disjoint pairs admitting such a schedule and value assignment.
In particular no arbitrary helper path is needed, and each temporary
root needs only one uninterrupted occupation.

Execute any equivalent script on the precise required input. Select
the first removal or overwrite at each input and last establishment
at each output. Exact inputs must be acted on to test them. Every
root must be touched by canonical uniqueness, so a temporary root
must actually hold a leaf. Select any one uninterrupted occupation,
beginning at a write and ending at its next overwrite or removal.
Do not assume the first and last values there agree. Shape enforces
all stated order constraints. A single primitive can cover at most
one selected departure and one arrival. If it covers both, it has
exactly the claimed form. Discard unselected operations and forget
the unselected half of any operation. This gives the lower bound
even when a program uses intermediate descendants or changes a
temporary value repeatedly.

Conversely issue exact deletes and vacancy puts for singles and the
declared moves or exact overwrites for pairs. At each root all old
leaves clear before new leaves accumulate. Occupying the root itself
rules out extra hidden descendants. Exact tests on original leaves
and the root visits therefore enforce the whole required domain.
An out-of-region leaf cannot interfere. Equivalently the synthesized
sequence recompiles to the given plan, which the code checks. These
arguments also handle an atomic move from a child to an ancestor
since source removal precedes the destination test.

For example, require the same one leaf at both ends below each of
two roots, with different values across roots and no other descendants.
Four moves via the respective roots suffice. Forcing all temporary
roots to use one shared label would lose this optimum.

## Eliminating tree depth from the exponential part

Call events on the actual roots boundary events. There are at most
2r for r roots. Enumerate their ordered grouping into singletons and
pairs, respecting the local order. A paired boundary step is fixed.
An unpaired boundary event may still share with an interior event.

An interior departure has a latest time, the arrival of its root.
An interior arrival has an earliest time, the departure of its root.
An interior pair fits exactly when the earliest arrival boundary
is **strictly** earlier than the latest departure boundary. They need
a free gap and the blocks themselves are occupied. For pairing a
single boundary event with an interior one the corresponding bound
is inclusive. All allowed interior pairs fit simultaneously because
a gap can hold arbitrarily many ordered operations. Place unpaired
interior deletions at the beginning and creations at the end.

Unify the values of paired root moves and the two events of each
temporary root. Reject conflicts. At most r value classes remain
undetermined. Use only endpoint values plus one scratch constant.
Any other value can be renamed to scratch because only equality
is required and such a class has no endpoint value.

For each label and subset of free classes assigned that label, solve
a bipartite maximum matching of remaining departures to arrivals with
the timing tests above. The two sides of any remaining possible pair
must agree in value. Same-position overwrites can only pair at a root
already handled, since an interior path lies across a strict barrier.
Combine the per-label answers by dynamic programming on disjoint
subsets of assigned classes. This avoids a number of value assignments
exponential in the number of roots with the alphabet size as base.

There are at most (2r)! times 2^(2r) boundary orders, by encoding
with a permutation and block breaks. Each order costs at most 2^r
matchings per label and 3^r subset combinations per label, times
polynomial bookkeeping. This gives fixed-parameter tractability
in r. The finite schedule and label certificate also give membership
in NP for the general exact budget problem. Together with BARRIERS.md
this establishes NP-completeness. The prototype enumerates orders
and is designed for few roots.

## Checks

Use events.minimum(plan, scratch). Run python3.13 -B -m unittest
test_events from this directory. Independent breadth-first search
tracked actual file states and root touches across two small name
universes including nested paths, 106,544 transitions and all 4,250
source-target pairs. The optimizer matched every distance. There
were 25,566 service events and 16,799 primitive steps in total.

A generated migration used real file names and values from
d6036f206787580a4b0f6d8548b43e1579589ecf, the first 64 entries under
crates and all 59 under scripts in a restricted input tree. Swapping
the two directory prefixes took 184 steps versus 250 singles.
Collecting both trees under scripts/new took 183. Each solved eight
boundary orders and 3,444 per-label matchings. Both recompiled and
executed to the intended tree. In both cases the individual primitive
updates still numbered 250. These optimizations save commands, with
no claim of fewer leaf writes, lower search cost or actual repository
modification.

Sat Dec 19 20:36:39 UTC 2026 parent 7abc13db303bcaa4b64c81dfcef15a8d741a62c6a5239a9b0edc54ec837bca7a new b6086d8b346c135b35d22fd73b7685547deebb928bd1647fcbdea9056156d160 op 3368. Clean CLI MCP 2bb27f6. Sync lifted zero. Verified 388 retained and 3 additions bytes modes. Scoped vepo check passed fmt only with Cargo.lock advisory. 407 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Saved replays matched. Sol events_review confirmed lower bound and need for per-root values. Cost unknown. Next preserved input variables and scratch.

Evidence manifest SHA-256 8bfd1b2ba4d9bd1dd58b7b4effdf38f1898642f345696a345405dbd0a9dadd71.
