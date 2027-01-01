# How much of a private verification state must be shared?

Each group has local ranked tests, each touchable by a declared
singleton or pair reset. No reset spans groups. The rank scale
0,...,R−1 is public. Tests, their ranks, statuses and reset graphs
may be private to the group. For the static question observe whether
the product is safe, or the minimum worst-case probes now for safety,
under DIRECTED.md. There is **one** shared future budget of two per
announcement. Communication here assumes honest deterministic parties
and reliable messages. It makes no privacy guarantee.

## A complete additive invariant

Take the signed debts at all rank prefixes. They add pointwise under
disjoint union because all induced graphs are disjoint unions.
The maximum positive entry determines minimum repair cost. Equality
of debt vectors therefore suffices for substitution in every such
context. Conversely every integer vector is realized by singleton
resets. For each positive first difference add that many unknowns
at that rank, and for each negative one add its magnitude in known
failures. The first difference starts from zero. To distinguish two
different vectors, negate the one with the smaller entry at a differing
rank and use that as context. One product is safe and the other is
unsafe. Thus the quotient is the additive group of integer R-vectors.
This inverse cancels current inspection obligations. It does not
undo changes to software or preserve future owner-specific actions.

## Two-party communication

Suppose each party has n tests, R≥1. Let k run from zero through
min(n,R). Define

    B(m) = sum_k binom(R,k) 2^k binom(m,k).

Even interactive deterministic protocols require at least log₂ B(n)
bits in the worst case. Each profile p of integer first differences
of total absolute mass ≤n can be realized with singleton resets and
pass padding. There are B(n) choices by support, signs and positive
magnitudes. The pairs (p,−p), interpreted cumulatively, are all safe.
For any two distinct pairs at least one cross pairing is unsafe.
A fixed transcript is a rectangle (each message restricts just its
sender's remaining possibilities), so all these pairs must have
different terminal transcripts. This is the fooling set argument,
also identified independently by Sol balance. For ordinary one-sided
output the same contradiction follows since the receiver's view
matches the safe pair with its own input.

For the upper bound use at most ceil(log₂ B(2n)) bits one way, plus
one bit if both parties need the safety decision. In the interval
accounting of DIRECTED.md each unknown contributes a positive suffix.
Each failure contributes a negative interval. For each known target
receiving arrows, choose one incoming source with latest expiration.
The positive target interval cancels exactly the terminal part of
that source interval from the target's rank onward. Every source has
at most one target. This also covers mutual arrows. Thus at most n
intervals remain, with total absolute first differences ≤2n. Changes
occur only at occupied ranks, hence at most n of them. In fact the
negative increment mass plus the positive peak debt is at most n,
since these are bounded by the failure and unknown counts respectively.
These are outer bounds. With n=2 the debt sequence (−2,0) passes
both tests but needs both vertices in the first prefix and hence
cannot change at the second.

Index the support and cumulative positive magnitudes as two subsets
with k elements and append k sign bits. The subset rank for increasing
zero-based entries x_i is sum_i binom(x_i,i) with i starting at one.
This follows by grouping subsets by largest entry and recursively
ranking the remainder. See [Cover, Enumerative Source Encoding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf).
The integer packet uses fixed public width, including unused codes.
Since binom(2n,k)/binom(n,k) ≤ binom(2k,k) ≤ 4^k, the gap to the lower
bound is at most 2 min(n,R) bits plus rounding and output. In particular
the order is log₂ binom(n+R,n), with leading coefficient one as the
aspect ratio diverges in either direction. Use Vandermonde's identity
on the unsigned sum to see this. For a public graph and public ranks
one can also send the ternary status vector.

## Running the protocol

A Site sends the profile code and two additional rank keys, the
earliest uncovered entry and the first failure, with R for absence.
A Board combines initial snapshots, then receives sparse updates.
For a publicly announced local reset, the owner sends the changed
first differences and refreshed keys. While debt remains positive
the coordinator dispatches a query to the owner with earliest uncovered
entry. That site inspects its local choice and replies with another
update. The greedy proof gives the same minimax guarantee independent
of tie choices. The first failure key at completion gives the answer.
Use only reset and query on active sites after the initial snapshot.
Do not run local repair independently.

The reference simulator accounts for fixed-width fields, without
network serialization. A status change touches its own positive
interval, its negative interval and the one possible target's positive
interval. Removing and adding three unit intervals gives at most 12
signed unit changes, so a reset packet needs at most 24. Use five count
bits, one sign and a rank index per unit, two rank keys per message,
and a site index per dispatch. The per-step cost is O(log(R+1) +
log(sites+1)) bits with publicly known sender of the reset. Initial
snapshots are separate. Costs omit transport headers and the edit
itself. If everyone knows the graph, ranks, reset indices and prior
outcomes, a common deterministic schedule needs only the answer bits.
This last model motivates OWNERS as a separate question.

## Evidence and scope

Sat Dec 19 16:47:40 UTC 2026 Slot 19 op 3273 e4c2ab9308c42f2c02a8ec02ebcce484af93f96bd2ac2a407d13252db148a3a4 parent db7c699173078931cc7eca394189e035ae9b81e1bc5ac4d2fff74d95a6fe17bc. Synced 230 retained and three new paths. Scoped vepo check fmt only with lock advisory and 214 direct tests passed. Usage 51 guarded edits, one earlier missing read, no bypasses. Current main checked at 16:42 UTC matches clean 2bb27f6. Replays matched byte for byte using python3.13 -B -P from Slot on oracle.py and panel.py with research/delta-algebra then 87 providers on PYTHONPATH.

Round-trip on 123,402 packet codes. Seeded two-site replay on 400 public test harnesses, 16,479 minimum costs versus 99, 8,400 answers matched direct truth including initialization. These are simulated logical bits. No network measurements.

Git 96 layouts from d6036f206787580a4b0f6d8548b43e1579589ecf (1,591 reads 48,886,358 bytes), 71 per variant, 21,148 controlled edits per variant. Four owners by touch component round robin. All answers checked. Split and reversal static packet budgets including keys were 4,930 and 4,597 bits vs public graph ternary vectors 8,141 and 10,614. Initial states all unknown, so a public initialization rule could omit snapshots here. Dynamic site packets used 573,675 and 631,907 bits vs resending changed owner statuses 1,779,534 and 6,350,783, plus shared dispatch charges 50,560 and 44,916. But under public graph, full global test indices plus answer cost only 202,415 and 193,878 bits. Even these indices are avoidable if every site maintains a public replica. Private messages cost more in this comparison. 25,280 and 22,458 inspections, including setup. The 19 extra reversal probes vs 103 reflect tie choices. Next 105 addresses shared schedules and the optimal number of owners contacted.

Evidence manifest SHA-256 d10346858d76ceaca811b570aa4f0d14e78da7fb83b6f24a2f0ebd1db858a2e1.
