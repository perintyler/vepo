# Find two probes guaranteed to take different branches

Given explicit ordered byte menus, a length and optional per-position allowed byte values, assume the unknown remaining observer is a deterministic tree of unary byte tests on the final text. A test may check membership in any subset of the byte alphabet. There must be at least k reachable leaves within this one outstanding problem. Each probe returns its trace. The scheduler cannot see future tests.

```python
from safe_pair import safe_pair

sites = [[b"00", b"11", b"10", b"12"]]
pair = safe_pair(sites, 2, 3)
assert pair is not None
for p in pair:
    assert sites[0][p.choices[0]] == p.text
```

The two witnesses contain occurrence indices in site order and the emitted bytes. None means every available pair could collide in some compatible k-leaf tree. It does not imply that all pairs collide in the actual tree. The planner checks that k is positive and feasible from the texts. A false promise of a lower bound on reachable leaves can invalidate a recommendation. Query failures and source acquisition are outside this model.

A common leaf for x,y must contain every feasible z choosing either x or y at each position. If e distinct texts lie outside that box, at most e+1 leaves can coexist with the merger. All counts through e+1 are possible by testing the box one coordinate at a time and splitting the outside branches. Thus require e ≤ k−2.

For k ≥ 2, count texts per coordinate and symbol only up to k−1. At each menu boundary and offset keep a capped dictionary of distinct suffixes with witnesses. Prepending a fixed word is injective, so truncating a contribution cannot lower the capped union size. A symbol reaching the threshold must occur in the pair at that position. Collect the remaining texts that carry any rare symbol. There are at most length × 256 × (k−2) of them.

If neither endpoint carries a rare symbol, advance two paths one byte at a time, requiring the pair to exhibit exactly the frequent symbols there. Retain distinctness as one bit and skip empty choices including terminal ones. If just one endpoint carries a rare symbol, fix it and solve for the other with additional masks. The two endpoints then jointly display a fixed set of symbols at each coordinate, so one completion suffices. Also try pairs from the explicit rare list. Once every frequent symbol is covered, only rare-bearing texts can be missed.

This algorithm is polynomial in explicit input size and k, with potentially large products, repeated capped passes and a cubic scan over rare texts. Exponential k can still make it impractical. No claim about native parser traces or optimal scheduling of a whole batch.
