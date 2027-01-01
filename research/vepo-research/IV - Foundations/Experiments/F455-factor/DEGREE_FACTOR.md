# Checking exact degree requirements

`degree_factor.factor` selects edges so each vertex has exactly its prescribed number of incident selected edges. Its result is a tuple of indices into the original edge list. An empty tuple is a solution. Only `None` means no solution.

```python
from degree_factor import factor

edges = ((0, 1), (0, 2), (0, 3), (1, 2))
assert factor(edges, (1, 1, 1, 1)) == (2, 3)
assert factor(edges, (2, 2, 2, 1)) is None
assert factor(edges, (0, 0, 0, 0)) == ()
```

Both arguments are tuples. Each edge must be a distinct pair of integer vertex IDs in increasing order. Vertex IDs start at zero and index the tuple of nonnegative demands. Edge list order is arbitrary. Malformed inputs raise `ValueError`. Degrees above the available counts make a well-formed instance infeasible.

The Tutte reduction creates one port per incidence. Local dummy vertices absorb all but the requested number of ports. A perfect matching must pair every remaining port with the opposite port of the same edge. The implementation uses Edmonds' alternating tree search with odd-cycle contraction. Multiple perfect matchings can encode the same original selection because dummy vertices are interchangeable. To check uniqueness, test whether any edge can reverse its selection status while meeting the demands.

This research routine is for bounded offline graphs. With m edges and n vertices it builds at most 4m matching vertices. The dense worst-case bounds are O(n + m²) storage and O(n + m³) work per call. No repository access or external solver is required.

From the repository root, run `python3.13 -B -m unittest discover -s research/foundations -p test_degree_factor.py`. Add research/foundations to PYTHONPATH for the example.
