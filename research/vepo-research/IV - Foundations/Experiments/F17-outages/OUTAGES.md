# Recovering live labels under shared dependency loss

A missing object can affect many requested paths. Give the planner the affected path set for each possible single stable source loss. Empty effects are equivalent to no loss. Two objects with the same effect cannot be distinguished. The nonempty sets must be laminar, meaning each pair is nested or disjoint.

A probe on a subset returns a complete dictionary if every member is readable. It returns a single erasure if any requested path is unavailable. Recover the unavailable **paths** and the actual reported labels for every readable path. For M distinct nonempty loss sets the planner uses at most ceil(log2(M+1))+1 probes. The worst case needs at least ceil(log2(M+1)), even with fixed labels. Fewer probes need not mean fewer path reads.

From this directory in Python 3.13 try

```python
from outages import design, acquire

paths = ("a.py", "b.py", "c.py", "d.py")
effects = [paths, paths[:2], paths[2:]] + [(p,) for p in paths]
plan = design(paths, effects)
hidden = set(paths[:2])
def read(keys):
    if hidden.intersection(keys):
        return None
    return {p: "clean" for p in keys}

lost, labels = acquire(plan, read)
assert lost == hidden and labels == {"c.py": "clean", "d.py": "clean"}
```

The callback's None has a precise meaning. Return it only for a confirmed atomic erasure due to the modeled loss. Otherwise raise on unknowns, transport failures, incomplete reports or an uncertain failure cause. A parse error is an observed label. Bind each path to its immutable target and verify metadata outside the planner. Do not infer the required stability or outage map from a generic command failure. Code checks reject some inconsistent traces. An out-of-model response may still alias an allowed trace.

All successful reads must agree over the decision horizon. Their union certifies the recovered labels under that premise. It does not establish contemporaneous provider availability under arbitrary change. This module operates on callbacks. It makes no changes to the Vepo CLI or store.

The construction follows longest paths in the containment forest. Prefixes of chains ordered by decreasing length are closed under ancestry. A prefix query finds the affected chain, then nested queries locate the exact loss and collect the remaining labels. A complete binary tree of height h≥2 requires exactly h+2 adaptive probes versus 2h fixed probes. General crossing supports can require a linear number of adaptive probes.

From the checkout root run

    python3.13 -B research/foundations/test_outages.py -v
