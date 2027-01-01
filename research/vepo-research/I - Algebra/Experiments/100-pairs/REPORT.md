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

## Verification and measured effect

Sat Dec 19 16:28:17 UTC 2026 Slot 19 op 3266 parent 672c238ffb55956862d3ab72bb0def75e4edaaf3f77df85347eef45f8239ab84 saved 561731d0bcfc5200608dcded4a00f6132c3ea4b156e1b4c5905abb2baa255bc4. Synced all 218 retained paths and three additions. Scoped vepo check ran fmt only with host lock advisory. 196 direct tests passed. Verified clean 2bb27f6 main CLI MCP. Usage at 47 guarded edits still one earlier missing read, no bypasses.

From Slot run python3.13 -B -P on probe.py, oracle.py and panel.py with research/delta-algebra then providers from 87 on PYTHONPATH. Probe compared simple graphs through five vertices at one rank, all rank boundaries through four and 330 seeded mixed systems. No error at one rank. The projection shortcut mismatched 178 states in the exhaustive ranked extension and 1,123 cumulatively after the seeded extension. The first mismatch differs from the Sol path and is preserved in probe.txt.

The minimax implementation versus 99 matched all 254,253 states across the 1,099 simple graphs of orders one to five and 69,714 more on 120 seeded systems through seven with singleton support. There were 60,950 checked updates and 477,883 all-pass repair probes across the states. The pilot used boolean arithmetic in the counter update. The saved version spells out the transitions. Both oracle and panel output replayed byte-identically.

Git panel d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 blobs and 48,886,358 bytes. Full 71 cases from 96 per variant, each with 21,148 synthetic point changes across its cases. All answers matched a scan and uniform 98 at a single rank. Split used 5,056 setup plus 20,224 update queries, identical to uniform, with 70,784 membership refresh calls. Reversal used 4,550 setup plus 18,345 update queries versus 6,617 plus 26,468 uniform. All 71 improved, 10,190 query eliminations in total and 77,914 refresh calls. No claim of time savings, coordination eliminated or average-case optimality. These results concern the yes/no observer. Experiment 99 measured a stronger ranked observer on only four files per variant. Next 101 studies the simplest outstanding interrogation obligation under larger edits.

Evidence manifest SHA-256 e098e440930eb0b92850fd971bf6d34577342202497a956d5a567c07c000c487.
