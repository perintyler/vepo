# Choosing a second batch of snapshot comparisons

Use the one-change and arbitrary faulty endpoint model in ANCHOR_AUDIT.md.
A pilot is one index compared with every other index. Its answers supply
candidate binary vectors relative to the pilot. A second batch checks
these predictions while inspecting positions that might change the diagnosis.

```python
from anchor_audit import request
from pilot_audit import plan, assess

history = tuple(f"{i:064x}" for i in range(5))
values = dict(zip(history, (0, 1, 1, 1, 0)))
pilot = 0
options = dict(labels=1, faults=1, stars=2, max_work=134)
first = tuple(values[a] ^ values[b] for a, b in request(history, (pilot,)))
forecast = plan(history, pilot, first, **options)
assert forecast.variable == (0, 4)
second = tuple(values[a] ^ values[b] for a, b in forecast.follow_up)
assert assess(history, pilot, first, second, **options) == "complete"
assert assess(history, pilot, first, (1, 0, 1), **options) == "diverged"
```

The example simulates replies. Obtain actual integer masks from the two ordered
lists of immutable ID pairs, keeping the same label order throughout. Propagate
read failures. Never substitute predicted answers for missing comparisons.
The caller is responsible for provenance, order and the model assumptions.

## What the result means

The forecast assumes every reported vector difference equals the XOR of two
fixed snapshot vectors, which may themselves be stale. It gives the fewest
faults needed within budget (None if infeasible) and the sorted positions
whose membership varies across possible supports (empty if infeasible).
It selects the pilot, variable positions, then remaining indices in order
until exactly s stars are covered. The forecast alone carries no guarantee.

Pass the original inputs and actual follow-up answers to assess. A mismatch
returns **diverged** and leaves the question undecided. When s ≥ 2f+1,
anchor_audit.verify can analyze this case with the same anchors and the two
answer tuples concatenated, using its own work allowance. Otherwise obtain
more evidence or abstain.

On agreement, **inconsistent** means no explanation fits, **complete** means
all promised completions have the same joint explanation set, and **open**
means at least two such sets are possible. These implications allow arbitrary
corruption at faulty endpoints, including on unread comparisons. Several
explanations can remain even when complete.

## Why the check works

Require f < s ≤ n−f−2. Every partial explanation has an honest anchor, so
on agreement every missing pair with two healthy endpoints has exactly its
predicted XOR via this anchor. Consequently the feasible supports equal those
of the reconstructed table. If a nonanchor varies, one explanation retains
it and at least one other nonanchor. Changing just their comparison removes
this explanation while keeping one where the first vertex is faulty. If
only anchors vary, every missing pair is either free for everyone or fixed
identically. This proves the test and optimality of covering all variable
positions when possible, given the first star and coherent replies.

For each possible first survivor, measure all masks relative to it. Kept
masks must grow by inclusion. Exclude the final position if keeping both
original extremes would leave a bit constant. Compute longest subsequences
through each position using forward and backward lengths. Only neighbor
gaps up to f+1 matter. If a longer subsequence than n−f exists, any one
survivor can be removed. Otherwise every feasible subsequence has length
n−f. A position is mandatory for a given start exactly when it is the only
possible occupant of its rank. Intersect mandatory sets across starts.

Each call charges n(f+1)(2(f+1)+8)+2m for the two directional neighbor
scans, position passes and pair visits, where m = sn − s(s+1)/2. Validation,
dictionary and set bookkeeping, mask widths and external reads are extra.
The second call recomputes the plan to avoid trusting a supplied forecast.
