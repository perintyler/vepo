# Exact repair by counting forced footprints

Take the independent test game in FOOTPRINTS.md. One rank, two
queries per turn, and explicit invalidations of at most two tests.
The observer says whether all pass. A known failed test never touched
by any footprint makes failure permanent and needs zero queries.

Otherwise let L contain the distinct **unique maximal** footprints of
known failed tests that have one. In graph terms a failed leaf forces
its edge and an isolated failure touched by a singleton forces that
singleton. A singleton at an endpoint of a pair is dominated. Write
W for the union of L and U for the unknown tests. Then the exact
minimum worst-case inspections now to be safe forever is

    max(0, |U ∪ W| − 2|L|).

### Proof

If the expression is positive after the current inspections under
passing replies, announce every member of L once. All queries can
receive pass. The inspector must have left at least one pending bit,
because the entire union with U needed checking and at most two
queries were allowed per turn. Every remaining known failure has
two or more incident pairs. When just one bit is pending, invalidate
a pair hitting a known failure and avoiding the pending bit. With
more pending bits any pair hitting a failure suffices. There are at
least three unresolved bits before each response. At least one
remains unresolved until no known failure survives, contradicting
correctness by indistinguishability. This includes immediate loss
if there were no failures to begin with. Each current query under
passing replies can lower the difference by at most one.

Conversely a positive difference can be paid exactly with queries
outside W since |W| ≤ 2|L|. A failure reply can only help. It might
force another footprint, which adds at most two to the union for
two extra credits, or give permanent failure. At difference ≤ 0 the
answer is forced since without known failures there are no unknowns.
Invalidate any nonempty footprint E. If L is unchanged, the difference
increases by at most two. Otherwise the removed failed leaves or
isolated failures have a common unique maximal footprint containing E
and L loses just that member. Thus the union with U cannot grow,
and the difference increases by at most two again. Two queries now
suffice to restore the invariant, completing the induction.

### Maintaining the bound

Count forcing failures by footprint and forced footprints by test,
tracking both union size and the uncovered unresolved indices in
a dense array with inverse indices and swap deletion. A status change
affects at most one forced footprint and its at most two endpoints.
Preprocessing and storage are linear in tests plus input incidences
and number of footprints. Per announced change the implementation uses
constant expected dictionary work and amortized constant array work
besides the queries, under ordinary hashing assumptions, for bounded
size declarations without repeated indices. Initialization may need
n queries. Query order within the uncovered set affects actual work
but never the minimax guarantee. Call repair before the first step.
The user must declare all possible resets and supply consistent results.
A callback failure can leave repair unfinished.

The related [Dynamic Boolean Formula Evaluation](https://doi.org/10.4230/LIPIcs.ISAAC.2021.61)
by Das et al. gives the data structure the index of a variable to
flip. Here only the invalidation is revealed and even the value of
a single affected bit may cost a query. The claim here concerns
optimal interrogation under a hard continuing budget. No priority
claim is intended.

### Why the formula cannot just be stacked

Sol pairrank's corrected adversarial example uses vertices a,b,c,z,
ranks 0,0,1,1 and pairs ab,ac,bz. Failures are a,z and b is pending.
Projecting to the first rank forces ab. In the full problem bz
is forced. Each projection separately admits zero queries. Reset
ac with all passing replies. The first rank requires inspecting a
and b. Reset bz next. Three pending bits c,b,z remain and two
queries cannot suffice. This falsifies the combination even on a path.
The finite recursion still applies with distinct priorities or ties.
