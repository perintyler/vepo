# Checking a snapshot of paired sites

Each edge describes two distinct software sites. The first belongs to the lower-numbered group and the second to the higher-numbered group. A one means that a site differs from its baseline. The reports give the exact changed-site count per group and the parity of each site's pair. If groups also have private sites, read them and subtract their changes before constructing the plan.

```python
from change_plan import ChangePlan

edges = ((0, 1), (1, 2), (2, 3), (0, 3))
plan = ChangePlan(edges, (1, 1, 1, 1), (1, 1, 1, 1))
assert plan.variable == (0, 1, 2, 3)
assert plan.probes == (3,)
# Directly read the first endpoint of edge 3, in group 0.
assert plan.decode((0,)) == ((1, 0), (1, 0), (1, 0), (0, 1))
```

Use a tuple of distinct edges with strictly increasing endpoints, a tuple of nonnegative counts indexed by group ID, and an integer bit per edge in a tuple. Keep the snapshot fixed. Read all requested first endpoints in one batch. Supply a tuple in probe order, including an empty tuple when no probes are needed. The returned pairs are in input order. Malformed or impossible reports and incompatible replies raise `ValueError`. Consistency does not attest that a provider reported the intended snapshot.

An even pair contributes both endpoints or neither to the group counts. An odd pair contributes exactly one, represented by subdividing the edge with a vertex of required degree one. The [degree solver](DEGREE_FACTOR.md) finds an explanation, then tests whether each edge can reverse its endpoint statuses. The planner probes only variable edges outside a spanning forest. Peeling the forest determines all remaining bits and checks the counts. This gives a sufficient batch, which can exceed the smallest possible batch on individual snapshots.

For n groups and m addresses, planning makes at most m+1 factor calls and uses O(n + m²) peak storage and O((m+1)(n + m³)) worst-case work. Decoding takes linear expected work with Python sets. This bounded offline experiment assumes exact group counts. It cannot consume the coarser reports from `EditIndex.first_batch()` directly and installs no hooks.

From the repository root run `python3.13 -B -m unittest discover -s research/foundations -p test_change_plan.py`. Add research/foundations to PYTHONPATH for the example.
