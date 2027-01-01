# Schedule a two-success gate on a worker pool

Use the same complete count format as [PAIR_GATE.md](PAIR_GATE.md). Checks are independent to execute and have equal duration. Outcomes may be correlated. Each batch sees results of earlier batches only. The budget must cover all but one check, even when no one reports success.

```python
from round_plan import schedule
from quota import resolve

width = 4
p = schedule(width, ((5, 1), (9, 1), (10, 1), (4, 3)), workers=2, limit=2)

# Simulate a new row. Start on the all-zero schedule.
row = 0b0110
root = p.parent.index(None)
skip = root
unseen = (1 << width) - 1
active = 0
for batch in p.batches:
    # After a single success replace its parent with the original root.
    issued = tuple(root if i == skip else i for i in batch)
    mask = sum(1 << i for i in issued)
    assert mask & unseen == mask
    was_empty = not active
    active |= row & mask
    unseen ^= mask
    if was_empty and active.bit_count() == 1:
        skip = p.parent[active.bit_length() - 1]
    answer = resolve(width, 2, unseen, active)
    if answer is not None:
        break
if answer is None:
    # Budget exhausted. Resolve the outstanding check before deciding.
    answer = resolve(width, 2, 0, active | (row & unseen))
assert answer is True
```

The returned batches cover every nonroot once. Run them as written until the first success. If exactly one success arrives in that batch, reserve its parent and put the original root in the parent's future slot. The parent is always later or already the root. Two successes settle the gate. A forced negative may also stop early. An unresolved gate needs a final observation.

- `risk` is the probability of still needing the final check under the input counts.
- `optimal_sequential_risk` is the minimum possible with unrestricted rounds.
- `original_rounds` is the shortest schedule for the particular sequential tree selected by the pair planner with the requested workers. Equally good trees may be faster.
- `depth_counts[d-1]` counts vertices at depth at least d in the returned tree. Its shortest schedule with P workers takes the maximum of d−1 plus this count divided by P rounded up.

When the chosen optimum fits, the scheduler keeps it. Otherwise it shortens the tree, then uses a fixed omission if that option costs no more. Repair is a bounded approximation. It can miss a better deadline-feasible policy. Historical risk does not certify a future change.

## Construction

Hu's scheduling rule runs the deepest eligible children first. For a new deadline calculate spare slots as workers times rounds minus the number of nonroot vertices. If there are at least two workers, every tree of height at most 1 + floor(spare slots / (workers − 1)) fits.

For a short deadline, create enough children of the root for the final batch and attach the remaining checks to a child with low incident pair mass. For a larger height allowance T, keep a shallow connected prefix of q = floor(T/3) vertices. Choose an outside hub of minimum incident mass, attach it as cheaply as possible to the prefix, then direct one residue class of depths modulo q to the hub. Choose the class with minimum new edge cost. The height becomes at most 2q. Added risk is bounded by the hub's incident mass fraction divided by q. The constraints are 2..4096 checks and 1..4096 workers and rounds.
