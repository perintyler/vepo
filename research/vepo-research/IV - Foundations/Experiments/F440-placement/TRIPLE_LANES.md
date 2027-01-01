# Planning disjoint triples for the edit index

Use this offline planner with a stable partition of dense site IDs into three-site transactions. It asks each site whether any partner is in a specified pool. The pool is a union of at most two Python ranges. A provider with the full groups can simply place members directly. This example simulates a provider exposing only yes or no.

```python
from edit_index import EditIndex
from triple_lanes import triple_lanes, triple_slots

groups = ((0, 3, 6), (1, 4, 8), (2, 5, 7))
peers = {x: set(g) - {x} for g in groups for x in g}
batches = []

def query(batch):
    batches.append(len(batch))
    return tuple(any(y in pool for pool in p.pools for y in peers[p.site])
                 for p in batch)

lanes = triple_lanes(9, query)
assert batches == [6, 4]
slots = triple_slots(12, lanes)
index = EditIndex(12)
for x in groups[0]:
    index.transition(slots[x], now_changed=True)
assert index.recover() == tuple(sorted(slots[x] for x in groups[0]))
```

## Cost and placement

Each site prefers its ID modulo three. The first member of each preference in a transaction keeps its lane. For each other member, one more answer selects the remaining lane. If all three prefer the same lane, the two later sites take the next two lanes in cyclic order. A single triple of sites 0, 1 and 2 requires no calls.

With n sites, the first batch has n−3 probes. The second has one per lost preference and is omitted if empty. Pass `feedback=False` to send 2n−6 probes in a single batch. Empty batches never reach the provider. Keep the same site dictionary and partition throughout. The reply must be a tuple of Booleans in request order. A balanced result cannot certify honest answers.

For even index width w at least six, set D = floor(w/3). Up to D−1 triples fit. The layout uses three groups whose complete parity neighborhoods share two addresses. It leaves the corresponding slots on the two outer groups unused. Every assigned site therefore has its own parity address, and each triple touches three different group counters. All changes among the assigned sites fit the edit index's three-active-group guarantee. Any nonempty union of complete triples uses w first reads and 3D−2 second reads.

This counts exclusive write conflicts within one transaction. The index is serial. Neither the planner nor the index coordinates concurrent calls. Keep other slots at baseline and supply each actual status change once. No repository data is modified by the example.

From the root, run `python3.13 -B -m unittest discover -s research/foundations -p test_triple_lanes.py`. Add research/foundations to PYTHONPATH for the example.
