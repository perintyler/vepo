# An exact compiler from edit histories to multicover

Use REPLAY.md, with a finite trace and an arbitrary continuation
guarantee after each answer. Tests are unit-cost and independent.
For each initially pending test and each reset endpoint create a
separate lifetime ending just before its next reset or at horizon.
Known failures are the surviving initial ones on passing replies.

At every turn including setup, for each prefix P, let A be all active
lifetimes in P outside the forced union W of DIRECTED.md. Require
the set of paid lifetimes to hit A at least

    max(0, |A| − I − 2|L| + |W|)

times. Even a single payment can contribute in many rows. The minimum
multicover size equals the exact worst-case inspection count. Every
schedule on the passing branch pays for at least these lifetimes by
the corresponding turns. Conversely virtually pay each chosen lifetime
at its birth. The rows certify feasibility and lazy realization in
REPLAY.md restores the two-query budget without extra payments.
The same schedule under arbitrary replies is corrected with surviving
actual failures. The quotient preserves this objective, without
identifying histories for arbitrary future observations.

History constructs those rows explicitly. cover forces all members
of saturated rows, merges equal supports by maximum demand, then
branches on a row with fewest minimal combinations. Every feasible
cover contains some such combination, so memoized minimization on
the residual rows is exact. The solver is exponential and intended
for small residuals. The optional limit counts distinct recursion
states only. It cannot bound branch iteration cost or Python stack
depth. An exceeded bound raises and never certifies optimality.

## Hard even with only singleton edits

The budget decision is NP-complete. Membership follows by verifying
the polynomially many rows. Reduce from nonempty coverable
[Set Cover](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf)
with n sets and m elements. The pair graph will be a forest of
diameter at most four per tree. Every singleton is also allowed.
All actual edits are singletons. Future certification still accounts
for the declared pairs.

Take a rank-zero initially pending variable per set. Put B=n+1
isolated initial failures at each rank 0 through m+1. Stage t, from
1 through m, has target prefix ending at p=m+1−t. For every variable
whose set omits element t, put a private rank-zero initial failure
adjacent to that variable and a private passed test of rank p+1.
These helpers are installed for all stages from the beginning.

Let c count sets covering t. The stage resets B(p+1)−c+1 distinct
private passed fillers of rank p once each, then resets each again,
then resets every private failure for this stage. After all stages
reset each variable, then each isolated failure. Every last lifetime
of a reset test is forced since no failure survives in the final row.
Pay these virtually at birth. Only initial variables and the first
filler lifetimes remain to optimize.

At peak filler load, the target prefix includes B(p+1) isolated
failures. Earlier helpers have vanished. Later helpers see both
neighbors. Current helpers each point at their own variable, so
exactly the noncovering variables are protected and these disjoint
arrows give no spare credit. Thus at least one covering variable or
one local filler must be paid. Conversely that suffices throughout
opening and closing. Lower prefixes see at most n variables, and
higher prefixes have at least B extra credits for at most n extra
variables and one extra filler. At transitions there are at most n
variables until all disappear before the isolated failures are
removed. Replacing a paid filler at an uncovered element by an
arbitrary set covering it never increases the number paid. Hence the
exact cost is the number of distinct reset tests plus minimum cover
size. This additive identity does not imply a multiplicative
approximation lower bound. Independent Sol hardreplay audited the
prefix and transition argument.

## A separate fractional obstruction

Even when only singleton resets are declared, arbitrary closed
interval jobs with rank and static nondecreasing prefix capacities
embed. Use isolated failures in each rank equal to the increase in
capacity. Give every job a separate passed test. Reset it at arrival
and again at departure, opening all arrivals at a time before any
departures there. Finally reset all failures. Last lifetimes are
forced as above. Maximizing the number of unpaid jobs is exactly
selecting intervals respecting the prefix capacities at every time.
This is distinct from fixed slot assignments in
[Chrobak et al.](https://arxiv.org/abs/2206.05579). Here only the
counts matter and they can be rematched freely.

For capacities one then two, use high jobs [1,3], [1,1], [3,3] and
low jobs [1,2], [2,3]. Keeping four is impossible. Removing only a
high job leaves both low jobs at time two. Removing only a low job
overloads the other endpoint. Keeping the three high jobs works.
Yet half of the spanning high and both lows plus both full singletons
gives 3.5. As Sol laminar observed, if h is the spanning amount the
objective is bounded by 4−h from the two endpoint constraints and
3+h from the low constraint and singleton bounds. So 3.5 is exact.
This rules out integrality of the natural relaxation. It leaves the
complexity of static interval packing open here.

## Evidence

Sat Dec 19 17:04:12 UTC 2026 Slot 19 op 3281 475682161cb018ea8650b6c7ab0d17a457f5cf8b98879d84d5665f36af492267 parent 85c4edb9ded8f8f0ed8ef0af35a41564daf22240bf71764b2d6eb96837722ee6. Synced 239 retained and three new paths, scoped vepo check fmt only with lock advisory, 226 direct tests passed. Usage 54 guarded edits and one earlier missing read with no bypasses. Sol laminar audited the static obstruction and Sol hardreplay checked the stronger reduction and intermediate prefixes. Replay oracle.py reduction.py panel.py with python3.13 -B -P from Slot, research/delta-algebra then 87 providers on PYTHONPATH. All saved replays matched byte for byte.

All 39,126 traces from 106 exhaustive through three tests plus 2,400 seeded cases matched the independent all-pass dynamic program using 99 for viability. 149,018 reference states vs 46,064 residual cover states, excluding compilation of 187,648 rows. 150,958 optimal probes vs 150,959 greedy. Every coverable set family through three elements (230) gave predicted cost across 28,127 observation turns, 18,099 forced plus 324 additional. The singleton interval example required nine of twelve payments, leaving three unpaid.

Git 96 panel d6036f206787580a4b0f6d8548b43e1579589ecf (1,591 reads 48,886,358 bytes). First four touched positions corrupted then restored, 71 files and 568 updates per variant. Initial statuses known. Full scan checked every corrected actual answer. Split used all 568 inspections, reversed required 82 of 600 with 68 forced. Exact tied farthest throughout. Thus little empirical reason to pay for exact planning in these short windows. No timing claims. Experiment 108 asks if even the path incidence representation in 96 can encode hard instances.

Evidence manifest SHA-256 03faf434efb98ff3a17e4a01fbea35082af7fe9ac5760dc1f57f1b2e12d1f496.
