# Filling three index groups

Use `full_triples` when there are exactly D disjoint triples, where D is the even index width divided by three and rounded down. The sites have dense IDs from 0 through 3D−1. For fewer triples see [the partial layout](TRIPLE_LANES.md).

```python
from edit_index import EditIndex
from full_triples import full_triples

groups = ((0, 1, 2), (3, 4, 5))
peers = {x: set(g) - {x} for g in groups for x in g}
batches = []

def query(batch):
    batches.append(len(batch))
    return tuple(any(y in pool for pool in q.pools for y in peers[q.site])
                 for q in batch)

plan = full_triples(6, query)
assert batches == [3, 2]
assert plan.extra_probes == 2
index = EditIndex(6)
for x in groups[0]:
    index.transition(plan.slots[x], now_changed=True)
assert index.recover() == tuple(sorted(plan.slots[x] for x in groups[0]))
```

The planner calls the same trusted provider throughout. The [lane protocol](TRIPLE_LANES.md) uses one or two batches. Set `feedback=False` for one lane batch. Either mode may still require a final batch of one or two singleton probes. Empty batches are skipped. The planner uses only the lane assignments to decide which follow-up questions to ask.

The full groups share two parity addresses. A shared address is safe only when its two sites belong to different transactions. Two sites that lost different preferred lanes cannot be partners. Nor can a losing site belong to the same triple as a later winner of that preference. The planner tries every choice of middle lane and uses these exclusions before asking for missing evidence. A positive probe identifies a partner, so another site in that same outer lane is a safe substitute.

The output gives the lane and index slot for each site ID, plus the number of follow-up probes. The slot mapping can reorder the three lanes. Local planning takes linear work and space excluding provider costs. The serial index can recover every union of the specified transactions, assuming all other slots stay at baseline. Any nonempty union uses 3D−2 second reads. Disjoint writes are guaranteed within each specified triple only. Changing the triples or inserting additional sites invalidates the guarantee. No hook installs this mapping.

Run `python3.13 -B -m unittest discover -s research/foundations -p test_full_triples.py` from the repository root. For the example, add research/foundations to PYTHONPATH.
