# When an edit can invalidate only declared test sets

Retain the ranked observation of GAME.md with independent test
outcomes. Each turn the adversary invalidates one entire declared set
E and the inspector may ask b unit-cost queries before answering.
Assume b ≥ max |E|. A safe state both forces the answer now and admits
a strategy for all future turns. Write F for known failures and U for
unknowns. All other tests are known to pass.

## Finite minimax algorithm

Knowing more cannot hurt. Replacing a known pass by a known failure
also cannot hurt. To see both facts simulate a successful strategy
from the weaker state. Ignore extra knowledge and mask the additional
failure as a pass until its next invalidation. Correct the reported
answer by including the hidden failure's own rank while it persists.
Therefore the hardest reply to each new query is pass. In a decision
tree the all-pass path gives a fixed inspection set no larger than the
worst case. On all other outcomes the resulting state is at least as
useful. This holds for optimal current repair as well as future turns.

Require the current result to be determined. For every E touching F,
there must be a subset Q of U ∪ E of size at most b making the state

    (F minus E, (U ∪ E) minus Q)

safe. This recursion decreases |F|. For E disjoint from F, inspecting
all of E restores at least the original information and may find
additional failures. Consequently the recursion is necessary and
sufficient. For sufficiency one can keep a simulated certified state
with the smaller failure set, treating new failures as passes and
correcting the answer until they are invalidated. Steps with disjoint
E can be handled while keeping the simulated state unchanged.

The implementation searches current inspection sets in increasing
size, including all unknowns strictly earlier than any known failure.
It returns a smallest set sufficient even on all-pass replies. Indices
are zero based. To use after an actual change, remove E from F, add E
to U, call repair with limit b, inspect the indicated tests and update
both sets. An empty set suffices in an already safe state. A None result
means no plan within the supplied limit. The method is exact on small
systems. The depth is linear in the number of tests. Without memoization
the computation uses polynomial space, although the enumeration can
take exponential time or more. The cached variant may retain up to
three to the power of the test count many states. Python recursion
limits and available memory restrict practical sizes.

## A static cover test fails

Even for one rank every collection covering F must have total
inspection budget at least the size of its union with U. Announce that
collection in succession and return only passes. At the end every
unknown must have been inspected since its most recent invalidation.
However this condition is insufficient. Independent Sol footprint
found the path on vertices 0,1,2,3 with failures 0,2 and unknowns 1,3.
Take b=2. Every cover uses at least two edges, so the static bound
holds. Invalidate {0,1} first. At least one of 0,1,3 remains unknown
under passing replies. Invalidate the edge containing 2 that avoids
that unknown. Now three unknowns and no known failure defeat the
inspector. Which edge to choose depends on earlier inspections.

## A hardness boundary

Safety is coNP-hard even with a single rank, and belongs to PSPACE.
Reduce from [Set Cover in Karp's list](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf).
Take a nonempty ground set of m tests, all initially known failures.
The candidate sets are precisely the invalidations. For 1 ≤ k ≤ m set
b=m and add km+1−m unknown tests outside every invalidation. A cover
in at most k updates leaves insufficient budget to inspect all km+1
tests. Conversely, if more than k updates are needed, spend the first
k−1 steps on the external unknowns. At step k inspect the last external
bit, which is possible because an original failure still survives.
From step k+1 onward inspect all m ground tests every time. External
results persist. Thus safety is exactly the absence of a cover of
size ≤k. The reduction is polynomial and uses a growing budget. It
does not establish hardness for pairs or for fixed b.

## Evidence and limitations

Sat Dec 19 16:23:10 UTC 2026. Parent 10e1528cedd1e7215204c26bbfcb2662c5e13f2eca05915cdb5329d40328ee83. Slot 19 op 3263 672c238ffb55956862d3ab72bb0def75e4edaaf3f77df85347eef45f8239ab84. Guarded create and sync verified 215 retained and three added paths. Scoped vepo check ran fmt only with host lock advisory. 191 direct tests passed. Repo main still clean 2bb27f6. Usage through op included 46 MCP batch edits with one historical missing read and no bypasses. Most CLI commands are per-path verification, still a candidate for batched manifest verification.

Replay oracle.py, cover.py and panel.py with python3.13 -B -P from the Slot, research/delta-algebra first followed by the same providers as 87 on PYTHONPATH. All three matched saved replays byte for byte. The first oracle attempt generated unordered ranks rejected by 98. Retained unsorted.py and oracle.err. The first test expected too much immediate work on a tied pair. Retained first_test.py and initial.txt.

Independent greatest fixed point on all tied and distinct rank simple graphs of order 2 through 4 plus 80 seeded systems through 6 tests agreed for 31,194 states in 228 settings, including 12,375 safe, 161,745 transitions and 98,711 possible reply vectors. For nonempty footprint families we spent 34,203 worst-case probes, saving 16,175 against 98 over 10,783 improved states. The static relaxation missed 236 unsafe forced states on tied four-test instances. Sol footprint supplied the adaptive witness. All 402 reduction instances through ground size three agreed, including 111 safe.

Git d6036f206787580a4b0f6d8548b43e1579589ecf panel from 96 read 1,591 blobs, 48,886,358 bytes. Only four of 71 cases per variant met the nine-test limit. Per variant 120 synthetic point updates on those layouts. Uniform spent 115 queries including setup, exact used 23 setup plus 92 on split and 23 plus 41 reversed. Every answer agreed with a scan. This measures test probes under an independent-outcome guarantee. No timing or net compute gain inferred. The cutoff motivates 100, a closed form for pair footprints.

Evidence manifest SHA-256 5b10d730cf026ebfaa29aaa8657ef601233357d89b1d9b53d124fe26c4504293.
