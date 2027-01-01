# Which hunk coordinates can a sender omit?

Algebra f4d6ab73282475e3fcef70f1f6b048f0bab4f9bfc84b1bb0f17a90600b074eb9, clean Vepo 2bb27f6. Pinned d6036f206787580a4b0f6d8548b43e1579589ecf. Python 3.13.12. No Slot change.

## Model

Fix a source byte string and an ordered list of h edits, each replacing a given old substring with fixed bytes, possibly empty on either side. Each edit has its own explicit sorted set of valid matching starts. A legal tuple leaves at least one unchanged byte between adjacent removed spans, and all edits read the same source. One legal intended tuple is known. Pinning index i transmits its intended position at fixed nonnegative cost. Require every remaining legal placement to produce the same final bytes. A stronger observer requires the intended coordinates themselves. Source access, order and exact old and new fragments are assumed. A promise that the source will be reacquired successfully or that the result remains valid on another base is absent. The motivation is context matching as in [GNU patch](https://www.gnu.org/software/diffutils/manual/html_node/Inexact.html), with a different simultaneous-placement contract.

## Characterization

Call a position good if replacing its edit alone there yields the same bytes as at its intended start. For p<q, removal length m, emitted string v, source s, the exact comparison cancels to

    v + s[p+m:q+m] == s[p:q] + v.

All viable positions must be good. A feasible earlier alternative can use a feasible prefix and the intended suffix, as can its intended position with that prefix. Equality of both full results is precisely the single-edit test after canceling common outside bytes. Reverse this for later alternatives. Conversely feasible tuples are connected by moving one component at a time. Move two tuples left to their componentwise minimum in index order. All intermediate tuples respect separation and fixed pins. If all viable positions are good no move changes the output. This also proves the result in the presence of compensation between simultaneous edits. A complete output can agree by accident even though another viable tuple fails.

For each bad earlier occurrence at i, retain the intended suffix. Moving left through earlier edits, fit each at its latest allowed start no later than intended and leaving the gap to its successor. If no start works the occurrence is impossible. Stop as soon as an intended position fits. If l through i had to move, every placement using this occurrence must move all of l through i. The constructed placement moves only this interval. Thus a pin in [l,i] is necessary and sufficient to eliminate this occurrence. Necessity for byte equality follows also by comparing that placement to changing i alone back to intended. As the alternative approaches intended, l cannot decrease, so only the closest viable bad occurrence on this side matters. Mirror the argument for later positions.

There are at most 2h interval obligations. Process earlier starts in increasing order, carrying l at each viable start from the latest viable predecessor via a monotone pointer. Carry the current index instead when that predecessor is at its intended position. Reverse source coordinates for the other pass. This is linear in the number of supplied occurrences after byte comparison. For arbitrary weights let f(i) be the cheapest plan whose last pin is i and which hits all intervals ending before i. Use f(−1)=0 and a zero-cost terminal h. The predecessor j<i must satisfy j≥max{l : [l,r] is required and r<i}, with empty maximum −1. Earlier intervals ending before j were already covered. All others contain j. A sliding minimum gives linear work. Include the time and allocation for exact substring checks separately. The prototype does literal comparisons.

For exact identities the minimum unit pin set has an even simpler form. Pin every hunk that can move unilaterally between the intended neighbors. Each such pin is forced. Any alternative tuple with an earlier occurrence has a leftmost earlier move feasible against both intended neighbors. Use the rightmost later move for the remaining case. This uniqueness concerns inclusion-minimal sets, since zero weights may admit redundant hints.

## A lower bound and a failed stronger conjecture

If d unit pins are necessary for bytes, at least 2^ceil(d/2) different outputs are possible. Earliest-ending interval greedy yields d disjoint intervals and d hitting points by deleting the intervals hit at each chosen right endpoint. On each disjoint obligation two legal tuples agree outside the interval and give different bytes inside. Take every other such interval. Unmodified intervening edits separate the choices, so either variant can be used independently and each intervening cut has a fixed output offset. Thus all resulting words differ. The stronger conjecture 3^floor(d/2) times 2 for odd d failed. For aabb insert a at 0 or 3, b at 1 or 4, intended 0 and 4. Each unilateral inward shift produces aababb instead of aaabbb. Both shifts together are illegal. This forces both pins with just two outputs. Repeat separated copies, and add one separate binary ambiguity if needed, attaining the lower bound.

## Evidence

A fresh Sol reviewer independently reduced the problem to checking edge emissions at fixed offsets in a layered graph, then a shortest path over safe pinned intervals. The interval reduction avoids enumerating all adjacent candidate pairs. No historical priority claim for interval stabbing or shortest paths. Inference cost unknown.

From the saved Slot run python3.13 -B with oracle.py, full.py, mandatory.py and git_pins.py from this experiment, setting PYTHONPATH to the Slot's research/delta-algebra directory. Compare the corresponding output text (git_pins.py uses git.txt). All 38088 ordered two-edit cases on binary inputs through length three with old and replacement lengths at most one and arbitrary match subsets containing intended passed. Every pin subset was compared to a direct tuple oracle. 2500 seeded small random cases and four collision products passed. The two runs checked 152352 and 10686 pin sets respectively. Another 1400 seeded trials verified the exact-identity forced sets.

Pinned first-parent transitions with the same deterministic line alignment as 11-lines. Exclude creations. Every case is a consecutive version pair among 419 eligible paths. Each candidate starts at a line boundary, matches exact complete records and has the requested context. Insufficient lines at an end require the corresponding sentinel. All 902 cases per radius were processed without hitting the 2M-position budget. Direct old and output byte totals were 22580220 and 24668265 per arm.

| Neighbor radius | Materialized context bytes | Candidate starts | All coordinates | Pin every locally ambiguous edit | Minimum for positions | Minimum for bytes |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 1652768 | 33985 | 27071 | 1059 | 1059 |
| 1 | 3756594 | 34151 | 33985 | 94 | 24 | 24 |
| 3 | 9372550 | 34011 | 33985 | 19 | 0 | 0 |

An independent extremal-prefix and suffix check of the remaining placement domains after the chosen pins passed, plus direct intended output reconstruction. No example on this history improved by switching to byte equivalence. Enforcing order and separation did almost all the useful work. The context column sums matching neighboring payloads per hunk, including repeated material, before compression. It is a logical size, not measured transport. The zero-context case trades hints for much more matching work. Sending the mask of omitted fields, exact old/new text, naming the base, checking availability and identifying each target are separate costs. Alignment itself carries substantial information. Next optimize mixed context choices and measure actual encoding overhead.

Evidence manifest SHA-256 1c4b34a3972b6b00f799ce1dd1a949a42dc82e2fe7d90d4375a1c08405924877.
