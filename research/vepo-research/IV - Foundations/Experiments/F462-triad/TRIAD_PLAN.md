# Reading changes in three-site groups

Assign consecutive site IDs starting at zero. Each site has a bit indicating whether its value differs from the baseline. Supply exact counts for groups of three consecutive sites. Keep the same snapshot for every read.

```python
from triad_plan import TriadPlan

state = (1, 0, 0, 1, 0, 1, 0, 1, 0)
plan = TriadPlan((1, 2, 1))
assert plan.pairs == ((0, 3), (4, 6), (1, 7))
first = tuple(state[a] ^ state[b] for a, b in plan.pairs)
second = tuple(state[i] for i in plan.sites(first))
assert len(first) + len(second) == 5
assert plan.decode(first, second) == state
```

All inputs are tuples of integers. In a mixed group with count one or two there is exactly one site that differs from the majority. Within a fixed block of three mixed groups the planner reads three paired XORs in parallel, adjusts for the majority bits, then selects two direct reads. The table checks all 27 minority positions at import. Give the API raw XORs and raw site bits. An impossible transcript raises `ValueError`. A consistent transcript from stale snapshots can silently select a different state.

Groups of count zero or three are already known. In a partial block or a block containing any known group, read two sites per mixed group and infer the last by subtraction. For m mixed groups and t fully mixed blocks the planner requests 2m−t bits after the counts. Time and memory are linear in group count. No read is needed for an empty batch.

Five binary reads are necessary in the worst case on one fully mixed block because there are 27 possibilities. Six are necessary in a fixed batch even with arbitrary XORs. Differences of minority patterns in each group cover all even three-bit vectors. A fixed binary linear map must be injective on their six-dimensional product to distinguish every state. This comparison assumes a maintained XOR costs one read. Computing it by fetching both sites changes the cost. The example simulates responses and installs no index or hooks.

Run `python3.13 -B -m unittest discover -s research/foundations -p test_triad_plan.py` at the repository root. Put research/foundations on PYTHONPATH to run the example.
