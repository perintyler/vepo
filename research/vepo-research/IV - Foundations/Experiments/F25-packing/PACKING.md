# Adaptive collection with overlapping failure footprints

Suppose each group of k paths has k critical dependencies. Its path i requires every local dependency except i. Either none fail or exactly one dependency fails persistently. A damaged group has just one survivor. The caller supplies an anonymous all-or-nothing probe. It returns None on any intersection with missing paths and a complete mapping of requested indices to stable arbitrary labels on success. Every subset must be requestable. This experiment has no dependency on a native error string.

```python
from packing import acquire, pack

assert pack([5]*5, 5) is None
assert pack([6, 5, 5, 5, 4], 5) is not None
missing = {0, 2}

def probe(paths):
    if missing & paths:
        return None
    return {i: i % 2 for i in paths}

lost, labels = acquire([3, 2], 4, probe)
assert lost == missing and labels == {1: 1, 3: 1, 4: 0}
```

Use pack to check an identification deadline before issuing probes. It returns an integer for each possible survivor. Read each with the requested depth in bits, most significant first. Zero means success, one means erasure. A group splitting between two children must have exactly one candidate in the success child. Whole groups can go to either. A singleton already identified within its group can use any free leaf. Recursively enumerate splits with symmetry reduction among equal sizes. The resulting search is exact and can be exponential. Use small instances. A charge callback may raise to stop the search, which gives no feasibility verdict.

For physical group sizes of at least two, acquire with budget b uses an identification tree of depth at most b−1 and at most one additional call. It numbers paths from zero in group order. Every split requests the complement of the union of loss sets on its success branch. After any erasure the remaining live labels can be collected on the last call. On an all-success history the last split already collected the complement of the remaining possible loss, and the last call distinguishes it from no loss. For necessity, if two losses share a prefix then each has a required label unavailable in the other. One final call cannot distinguish them while obtaining both required sets of labels.

The implementation assumes the contract and checks returned keys and repeated values. Unavailable source, conflicting composition, empty result and parser error cannot be freely reinterpreted as an erasure. This model does not establish native failure behavior, certificate validity, storage cost or timing.
