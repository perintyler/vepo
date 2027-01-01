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
