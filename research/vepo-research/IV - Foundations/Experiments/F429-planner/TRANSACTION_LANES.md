# Placing co-edited sites on distinct lanes

Use this offline model when each site belongs to exactly one transaction of the same size, and every transaction needs distinct lanes for its writes. Number a stable list of paths from zero. A lane can be shared by sites in different transactions. This models separate transactions and excludes conflicts across them.

```python
from transaction_lanes import lane_count, rank_lanes, split_lanes

# The provider knows the partition. The two planners see only replies.
groups = ((0, 2, 4, 6, 8), (1, 3, 5, 7, 9))
peers = {x: set(g) - {x} for g in groups for x in g}
masks = []
for x in range(10):
    mask = 0
    for y in peers[x]:
        mask |= 1 << ((x ^ y).bit_length() - 1)
    masks.append(mask)

lanes = split_lanes(5, tuple(masks))
assert lane_count(5) == 6
assert all(len({lanes[x] for x in g}) == 5 for g in groups)

def query(active, both):
    live = set(active)
    def answer(x):
        others = peers[x] & live
        earlier = min(others) < x
        later = both and max(others) > x
        return int(earlier) + 2 * int(later)
    return tuple(map(answer, active))

assert rank_lanes(10, 5, query) == (0, 0, 1, 1, 2, 2, 3, 3, 4, 4)
```

## Choosing a protocol

* With one batch, supply a mask per site. Bit j says whether any partner has most significant differing bit j, counting the least significant as zero. This is one presence question per bit per site, at most n times ceil(log2 n) bits. Each pool is the opposite half of the aligned block of size 2^(j+1), clipped to the site range. Additional compression of sparse answers is outside this implementation.
* With feedback, supply a callback over an ordered tuple of remaining sites. Each round asks about earlier and later remaining partners, dropping both extrema in every transaction. The last two need only an earlier-partner test. This uses floor(d/2) batches for groups of size d and exactly d lanes.

For the first protocol, read a site's own bits at the reported positions, from high to low. These are the directions to that leaf in the transaction's binary tree after contracting unary nodes. The palette assigns different colors to any two leaves that could occur together. At each level one child takes colors from the low end and the other from the high end, in order of first appearance by depth. Two paths that could coexist have short enough combined length after they diverge to keep those colors disjoint.

Both methods require a truthful provider at one stable snapshot. Input checks catch some malformed replies. Neither method verifies global consistency or predicts future co-edits. For example, among 12 sites grouped by threes, the masks (9,5,5,9,4,2,3,3,8,2,3,3) force sites 0, 3 and 8 together by the top bit. But 0 and 3 would then need bit 1, which is missing. Reject untrusted input upstream. No Vepo hook or index is installed. When the planner already knows all transactions it can simply sort each one.

Run `python3.13 -B -m unittest discover -s research/foundations -p test_transaction_lanes.py` from the repository root. For the example, add research/foundations to PYTHONPATH.
