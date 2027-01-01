# Pricing feedback rounds under isolated comparison errors

This offline policy uses a known baseline for one binary label. Snapshot
indices run from 0 through n−1. The first changed position is cut.
A clean comparison (i,j), i<j, returns 1 exactly when i < cut ≤ j.
Assume exactly f incorrect comparisons on a uniformly random matching,
so no snapshot touches two errors. A star buys all comparisons involving
a given snapshot. The goal is to buy stars at both ends of every error.
For this model the goal is equivalent to a complete anchor audit.

```python
from fractions import Fraction
from matching_policy import build
from anchor_audit import verify

history = tuple(f"{i:064x}" for i in range(9))
p = build(history, 4, faults=2, stars=5, batches=2, max_work=360)
transcript = ()
step = p.decide()
assert step.probability == Fraction(37, 126)
# Simulate replies. In use, read the requested full ID pairs in order.
bad = {(history[0], history[1]), (history[3], history[4])}
while step.pairs:
    answers = tuple(int((a < history[4] <= b) ^ ((a, b) in bad))
                    for a, b in step.pairs)
    transcript += (answers,)
    step = p.decide(transcript)
assert step.probability == 1
masks = tuple(x for batch in transcript for x in batch)
check = verify(history, step.anchors, masks, labels=1, faults=2, max_work=649)
assert check.status == "complete"
```

Keep the full ordered immutable history fixed. Supply integer 0 or 1 per
pair and propagate read failures. The policy cannot authenticate answers.
Each decision lists already purchased anchors, additional anchors to buy
and the corresponding new pairs. The probability is conditional on the
observed transcript under the planning distribution. A zero still permits
a valid matching, but no plan can cover all its endpoints in budget.
The policy spends the remaining budget in one batch in that case.

A probability of None means no matching fits. Stop using this forecast.
Even a probability of one depends on the assumptions. Use the independent
ANCHOR_AUDIT.md check on the complete set of requested stars for a logical
guarantee under arbitrary faulty endpoint responses. An empty pair list
ends planning. When the model diverges before all stars are purchased,
the verifier may need more anchors.

## Derivation

Each flipped edge needs a faulty endpoint since it otherwise contradicts
a triangle through a healthy third vertex. With f disjoint edges, all
choices of one endpoint per edge work. An uncovered endpoint varies
between explanations. An unread edge to another surviving nonanchor
can distinguish two completions. Conversely, once all endpoints are
covered, every partial hypothesis shares a healthy anchor with a true
hypothesis. All unread edges are clean for the latter, so the XOR through
the shared anchor extends the former to the true table. All possible
supports are then confined to anchors, certifying the joint family.

Require 1 ≤ f, 2f+1 ≤ stars ≤ n−f−2 and 1 ≤ batches ≤ stars. Reserve
all mates exposed by earlier batches. With m pairs yet to find and r misses
left there are 2m+r+d unknown positions, d = n−stars. Try b fresh stars.
Of all subsets of size b, the count exposing a whole pairs, c single
endpoints and u isolates, with b=2a+c+u, is

    C(m,a) C(m−a,c) 2^c C(d+r,u).

Average the optimal continuation at (m−a−c,r−u) with one fewer batch.
Excess misses lose. In the final batch buy every known mate and all
affordable fresh positions. Remaining choices are exchangeable.

The build allowance counts at most batches × stars × (f+1)² ×
(stars−2f+1)² outcome cells. Exact fraction arithmetic and integer bit
widths are additional costs. Replay scans up to batches times the total
pair count per call. The pair count is n × stars − stars × (stars+1)/2.
No comparisons are issued by this module.
