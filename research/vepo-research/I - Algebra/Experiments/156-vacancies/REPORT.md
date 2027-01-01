# Shortest relocation when input values must survive

A partial bijection sends n>0 required, arbitrarily valued leaves
to n target names. The union lies in an antichain of roots R.
Every other comparable leaf is forbidden, including below empty
names. All other paths pass through. Count unit moves as in GUARDS.md
and allow puts and deletes as competitors. Preserve the exact domain
even when every required leaf maps to itself.

This is related to [Rideau, Serpette and Leroy on parallel moves](https://xavierleroy.org/publi/parallel-move.pdf).
Their temporary registers are available by assumption. Here a spare
name may change the accepted inputs and occupying a descendant blocks
its ancestor. A fixed point also carries a real guard obligation.

## Formula

Let c count cycles including fixed points, h count roots vacant at
both endpoints. The minimum length is

    n + max(c,h) + [all roots initially occupied and no fixed point].

On all successful inputs each original must be transferred symbolically,
since the output varies with that independent input variable and the
only primitive carrying an unknown value is a move. Equivalently
choose pairwise distinct fresh values absent from a finite competitor.
Every token has a last arrival, even at a fixed point, since its root
must be touched. Each cycle needs a further move. Its first departure
cannot reach its final place because either that place is its own
source or another cycle token still occupies it. The h other roots
need h distinct arrivals apart from all final arrivals. These bounds
can overlap.

When every root is occupied, the first move must park the source
below itself. Another region would be blocked, and touching outside
the roots would change the guard domain. With no fixed point, this
cycle needs a second extra move. Otherwise the parked token can
next move only to its final root. Its predecessor cannot finish
until the parked token leaves. Working back around the cycle, no
other member can finish first either. Constant operations cannot
release a required token without destroying its value.

## Constructions and scratch

When a vacant root exists, break cycles through it before filling
chains backwards. Use distinct doubly vacant roots as buffers until
exhausted, threading any surplus into the last cycle break or into
a chain move if no cycles exist. No extra names are necessary.

At full occupancy, if a fixed point exists, move it to child x of
its root. Child y of the same root now serves as a reusable buffer
for every other cycle, then restore x. Otherwise park an arbitrary
cycle member at its child x, process the other cycles via sibling y,
then park the first member's predecessor at y. Rotate the rest of
that cycle into the gap, move x to its destination, then y to its
parent. These are logical paths on prefix-free trees. No real OS
rename semantics are assumed.

One scratch name suffices when the sole root is fixed. At full
occupancy with more than one root, one name cannot suffice. Its
first use parks a value under its own source. With every other root
still occupied the only useful continuation using just that scratch
name is to undo the move. Moreover any nontrivial permutation needs
two simultaneous parked values. With at most one, the same argument
forces each departure to return to its own root, possibly via other
names beneath that root. For all fixed points, parking each under a
different child of its own root in turn gives peak one at the cost
of n distinct names. At peak one no other root can be opened before
the current one is restored.

## Checks

Call vacancies.relocate(roots, mapping) with mapping from original
to target paths. low_peak=True selects serial fixed-point parking
when applicable. Each result is recompiled for exact symbolic
comparison. Run python3.13 -B -m unittest test_vacancies here.

All 1,793 partial bijections over one through five roots agreed
with the formula, 56 requiring the extra move. A breadth-first
oracle on up to three roots with two scratch children per root
checked 40 cases through 9,154 transitions.

Generated permutations of the 425 real typed leaves at Git
d6036f206787580a4b0f6d8548b43e1579589ecf applied the moves and
compared every final tree. A one-position rotation took 427 moves
and a 25-position shift took 451. Adding a required vacant root
reduced each by one but changed the guard domain. An adversarial
extra leaf there was rejected. The guarded identity cost 850 moves
under both scratch policies. This is a limitation of the primitive
language. A compiled guard-only plan needs no net writes.

Sat Dec 19 20:40:28 UTC 2026 parent b6086d8b346c135b35d22fd73b7685547deebb928bd1647fcbdea9056156d160 new 6b02bfb7f709422b482b0be8c3ca0a6f2d08cfc60677265fca45fb65ef4b693a op 3371. Clean CLI MCP 2bb27f6. Verified 391 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 410 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Sol vacancies_review confirmed scratch frontier. Cost unknown. Next characterize symbolic plan realizability before addressing minimum length.

Evidence manifest SHA-256 24521bcd02b875624350c0ae0c3f2db9b69d435c313c6967650cb2697b4c171a.
