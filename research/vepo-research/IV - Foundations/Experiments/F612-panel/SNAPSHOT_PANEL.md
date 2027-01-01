# Planning comparisons with shared failures

Use a tuple of full Delta IDs in known order. A single observation changes
exactly once and stays constant on each side. If it changes between
snapshots i and i+1, comparison (a,z) returns whether a ≤ i < z. Inputs
can be any ordered subset of snapshots. The planner assumes unrestricted
pair comparisons.

Each demand (i,j,d) asks for d comparisons distinguishing possible
transitions i and j with no common endpoints among those d comparisons.
For separation despite f unknown faulty snapshots and g known erasures,
use d = 2f+g+1. For example, with one faulty snapshot the following plan
separates transitions 0 and 3. Other locations may still be plausible.

```python
from snapshot_panel import build, diagnose

history = tuple(f"{i:064x}" for i in range(7))
panel = build(history, ((0, 3, 3),), max_work=1200)
assert len(panel.request) == 3
changed = set(history[1:])
flags = tuple((a in changed) != (z in changed) for a, z in panel.request)
flags = (not flags[0],) + flags[1:]
possible = diagnose(panel, flags, faults=1, max_work=30)
assert 0 in possible and 3 not in possible
```

Evaluate the pairs in panel.request against immutable observations. Give
one boolean per comparison in order. For known erasures pass their snapshot
indices as a tuple in erased and supply None for every incident comparison.
Do not guess a flag on a failed read. Other than those erasures, up to
faults snapshots may give arbitrary answers on incident comparisons.

The result lists all compatible transition indices. An empty tuple signals
inconsistency. If several candidates remain, act only when the action is
valid for all of them. Neither the single-change promise nor the assumed
fault limits are certified by these observations. Even a unique minimum
explanation need not identify the actual faulty endpoints.

## Resource limits and scope

For n snapshots and m demand triples, build checks the allowance
(n+1)²(2n+2+2m) before solving. This bounds the number of difference
constraint relaxations. Each trial chooses a fixed number of snapshots
by bounding differences of prefix counts. Opposite pairs in the selected
order work whenever an even selection suffices. If every snapshot is
required and n is odd, the optimizer uses a path on an odd subset and
pairs the other sites. This minimizes the number of comparisons.

The resulting graph is a union of paths. A mismatch requires at least
one faulty endpoint. Taking alternate edges along every mismatch run
counts the minimum number of faults that explains the answers. The
diagnostic allowance is (n−1)(1+|edges|). Both allowances exclude input validation and ordinary
bookkeeping. All examples assume truthful immutable IDs and history order.
