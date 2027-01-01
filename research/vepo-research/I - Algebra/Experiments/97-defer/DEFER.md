# Deferring comparisons with a worst-case budget

Use the cost-ordered path edges of SURGERY.md. Each edge is known
equal, known unequal, or unchecked. A token replacement invalidates
only its incident tests. For an integer budget b≥2 maintain, in
**every** prefix of the edges ordered by rank,

    unchecked ≤ (b−2) ceil(known unequal / 2).

Use a fixed order for equal ranks. This is sufficient even if a
weaker certificate would work inside a rank. The first edge that is
not known equal must be known unequal. Thus the answer is always
available, with the stored length fallback if no edge fails.

## Algorithm and guarantee

After an update, while any prefix violates the bound, inspect the
earliest unchecked edge. The maximum positive excess over the right
side falls by at least one each time. Every violating prefix contains
that edge, and learning a new failure can only increase the allowance.
Initially each change can increase unchecked by at most two and reduce
the ceiling by at most one. It follows that b tests always suffice.
For a batch of d distinct changed positions the bound is bd. The
argument starts after construction, where all edges start unchecked
and at most the number of edges are tested. No equality between
different token versions is inferred.

The segment tree stores total excess and maximum prefix excess as
functions of the incoming parity of the failure count. A known failure
adds b−2 units of allowance when incoming parity is even, zero when
odd, and flips parity. Composition uses the left outgoing parity to
select the right summary and adds the left total when considering a
right prefix. The two earliest relevant indices combine by minimum.
Thus a test or invalidation takes O(log(N+1)) integer operations, the
answer takes constant time, and storage is linear besides the masks.

Budget two is eager. With no budget, stop as soon as the first edge
not known equal is known unequal, or all pass. All policies have
at most the initial edge count plus two tests per point update in
aggregate because each test consumes an unchecked edge. The unbounded
lazy policy can still spend N−1 probes in one update. On an N-slot
path ordered left to right, initially only the first edge fails.
Correcting its leftmost token forces every edge to be checked.

## Why postponement needs a budget

On the four-slot path a,b,c,d with increasing ranks let a=c=d and
b differ. Replace d, possibly with its old value. Its edge cannot
affect the current answer. Yet with only path-edge probes and no other
token observations a two-test guarantee forces checking it immediately.
Otherwise replace b next and consider the all-equal continuation. All
three edges now require inspection. For any untested edge, split
current values across that cut and put a third token at old b, with
old d equal to c. All previous replies still hold. This obstruction
uses versioned inputs with no notification of a no-op. Three probes
permit the postponement. This path experiment concerns a restricted
query model. The general algorithm provides a sufficient scheduling
rule, with no claim of instance-optimal work.
