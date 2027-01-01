# Read shared endpoint pages in two batches

Use `page_cover` when each chain has two private middle chunks and may also
have a low end, a high end or both. A mark on A at index i conflicts with
a mark on B in the same chain at any j ≤ i. Each chain has its own indices
starting at zero. The positions and their order define the policy.

```python
from page_cover import Chain, inspect, quote

chains = (Chain(1, 1, low=(0, 1), high=(1, 1)),
          Chain(1, 1, low=(1, 1), high=(2, 1)))
plan = quote(chains, 2)
assert plan.lower == plan.limit == 10
changes = {(0, "B", 0), (0, "A", 0)}
stored = [tuple(site in changes for site in row) for row in plan.pages]

def fetch(batch):
    return {p: stored[p] for p, sites in batch}

receipt = inspect(chains, 2, fetch, budget=plan.limit)
assert receipt.witness == (0, 0, 0)
```

Each middle argument is a positive length. An end is a pair of integer
vertex ID and positive length. The two ends of a chain must be distinct.
Each vertex pools high A and low B into an outer page, and their partners
into an inner page. The combined length must fit the capacity. The remaining
pages belong to one sign and one middle chunk each. The map is independent
of the chosen cover. Bind the ordered rows to one immutable input when
storing them. The reader checks reply structure and trusts the supplied
bits. See PAGE_CHAINS.md for the receipt convention.

The first batch reads every outer page and one middle page per chain.
A marked suffix of A needs only B through the last mark. A marked prefix of
B needs only A from the first mark. With neither mark, both signs of the
remaining middle chunk suffice. The reader returns early for an observed
conflict and checks all negative cuts against observed zeros.

The limit is three pages per chain plus one per vertex plus one per
selected vertex. Each chain with both ends present needs a selected
endpoint. Choose the middle page toward that endpoint, or toward a missing
end when possible. A second-batch inner read outside the selection replaces
one middle read. The optimal worst-case extra cost equals minimum vertex
cover for this map with independent bits. The returned matching certifies
a lower bound. Leaf removal closes the gap on forests. On the residual
graph both ends of a maximal matching give a cover within a factor of two
of the optimal extra cost. To use a better cover pass the same tuple of
distinct vertex IDs as `cover=` to both functions. A budget below the
chosen limit is rejected before any fetch, even if a different cover
would fit. Page counts exclude the cost of making the map and storing data.
