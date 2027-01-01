# Recovering change points with a local comparison error budget

Each binary label changes exactly once in a fixed, ordered history of n
distinct full Delta IDs. Choose a positive D. At each snapshot, at most
D comparisons involving it may report an incorrect mask. Count each
incorrect pair once against each endpoint even when multiple bits are
wrong. This model permits several errors at one snapshot. It also limits
how many errors that snapshot can make.

```python
from local_panel import count, request, decode

history = tuple(f"{i:064x}" for i in range(5))
values = dict(zip(history, (0, 0, 1, 3, 3)))
assert count(history, 1) == 7
pairs = request(history, degree=1, max_pairs=7)
# Simulated observations with one incorrect comparison.
answers = tuple(values[a] ^ values[b] ^ (3 if i == 0 else 0)
                for i, (a, b) in enumerate(pairs))
result = decode(history, answers, degree=1, labels=2, max_work=384)
assert result.gap_masks == (0, 1, 2, 0)
assert result.discrepancies == (pairs[0],)
```

Supply actual integer difference masks in request order. A set bit means
that label differs between the two snapshots. Preserve ID order, label
order and read failures. None means that no model within budget fits.
In a recovery, gap_masks[i] lists labels changing between i and i+1.
Initial values cannot be inferred from differences alone. Discrepancies
are comparisons incompatible with the unique fitted history. The result
does not authenticate the data or prove that the assumptions hold.

## Panel size

For n ≥ 4D+1 let B be the ceiling of (n−1)(2D+1)/2. The minimum fixed
comparison count for guaranteed recovery is B+D at n=4D+1, B+1 at
n=4D+2 and B thereafter. For 3 ≤ n ≤ 4D even the full graph fails.
This module handles only the feasible range with D ≥ 1.

Two different positions for a change disagree across the boundary of
an interior interval. A vertex with more than 2D comparisons across
that boundary prevents ambiguity. Conversely a bipartite boundary with
maximum degree at most 2D can be split into two groups of maximum
degree D by alternating colors from a proper bipartite edge coloring.
The two histories can then give identical observations. The designs
use near-antipodal edges in cyclic order on the first n−1 positions.
The two shortest feasible lengths require additional edges to the last
position to cover critical intervals.

## Decoding

For each snapshot, sweep candidate gaps in order. Count mismatched
neighbors separately per bit. A neighbor changes sides once, and the
snapshot itself changes sides once. Two scans, with complementary
starting masks, give all ranges that exceed budget. Add these ranges
using a second sweep to discard gaps failing at any vertex. Check the
remaining per-bit solution against the shared budget.

The implementation uses signed bit planes and clipped prefix sums.
At a segment of length L, an incoming sum beyond the signed range
[−4L, 4L−1] cannot approach zero within L steps. Saturating at each
level keeps the total mask arithmetic linear in n plus the panel size.
Python also sorts neighbor lists and gap boundaries.

For m pairs, provide max_work of at least 32(n+m) times the number of
64-bit words per mask, rounded up in whole words per mask. This is a
scan input allowance. Per row of degree q>D, the two local scans use
at most 6q events. The global scan uses at most 2(q+2) more per row.
The allowance accounts for padding to powers of two. Arithmetic,
sorting, Python allocations and external reads have separate costs.
