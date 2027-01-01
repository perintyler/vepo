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

## Evidence

Guarded op 3259 from ef3a770ca625b1ab64bfc70c751c8891844391f070efe72bcac5b92679b46633 to 92451f38cf0e27e1a63dbccf9d919da6c4827c7de25589ad0cf3f1c007c8c313. Clean CLI MCP 2bb27f6. Explicit sync, 209 retained and three added paths verified by bytes and modes plus new digests. Scoped check formatting only with lockfile advisory. Direct 182 tests passed. Sol liability independently established the three-edge obstruction. This builds on 96's threshold paths and [single linkage](https://doi.org/10.2307/2346439). No priority claim. Replay python3.13 -B -P on oracle.py and panel.py with saved research/delta-algebra and providers of 87 on PYTHONPATH. Saved replays matched. linear.py and *.linear preserve the earlier rule without rounding. Telemetry snapshot 330 MCP, 14,840 CLI and one known absent read.

* 288 instances, including all binary edge-rank vectors and binary initial tokens on four positions plus 160 seed 970 traces up to 50 positions. 9,201 point operations and 1,935 batches across six policies. Compared to direct minimum after each. 97,176 distinct-position edits summed across policies. All peaks within budgets, total probes across policies including initialization 83,046 vs 86,008 with the initial credit rule. On a 255-edge prefix spike, budget three used 254 initial and two update probes. Unlimited lazy took one initial and 255 on the update.
* On 96's Git data at d6036f206787580a4b0f6d8548b43e1579589ecf, 1,591 reads of 48,886,358 bytes, 71 cases for each variant. Every answer matched direct replay. Split variant 21,148 updates, all policies needed 5,056 setup and 20,224 further token probes, peak one. Reversed, 21,148 updates, compare budgets 2,3,4,8,16 and fully lazy. Setups 6,617 / 4,512 / 3,428 / 1,728 / 872 / 71. Update calls 26,468 / 17,882 / 13,522 / 6,738 / 3,414 / 284. Peak 2 / 3 / 3 / 4 / 2 / 1 respectively. Initial budget-three rule took 17,922 update probes. Fully lazy can lose on an adversarial trace. Costs count equality calls only. E.g. budget three recomputed 300,147 tree nodes in the reversed variant. This is not a timing comparison.
* Next determine exact safe deferral in an independent invalidation game.

Evidence manifest SHA-256 04572ea6a9db37e0128297eb84ffbc5c4f1bc7e47e3dcd746012a0751b663752.
