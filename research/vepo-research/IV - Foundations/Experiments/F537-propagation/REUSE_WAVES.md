# Checking ordered dependencies in batches

Use this research helper when a rule flags joint changes to a consumer A and a
reachable input B. Include the local pair at each index. The caller supplies
the full transitive relation and a stable pair of snapshots for each side.
A missing observation, a tool failure or a moving reference cannot count as
equality. An absence *verified on both snapshots* can count as equality if the
rule specifies that convention.

From this directory run the following with Python 3.13.

```python
from reuse_waves import inspect, plan

# Components 0 < 1 < 2. Each mask includes the component itself.
down = (0b001, 0b011, 0b111)
s = plan(down, rounds=2)
assert s.reads == s.sequential == 4
changed = {("A", 2), ("B", 0)}

def probe(batch):
    return tuple(site in changed for site in batch)

result = inspect(down, s, probe, budget=4)
assert result.witness == (2, 0)
assert result.reads == 2
```

One callback receives the whole batch of distinct sites and returns an
ordered tuple of booleans. A true value means changed. A witness gives the
consumer and input indices. Otherwise the unchanged bit masks together cover
every ordered pair. This certifies just the declared rule. Real build reuse
also requires a sound reason that the rule suffices for the cached computation.

## Planning before acquisition

For m indices, sequential gives the unrestricted worst-case optimum m plus
order width. The schedule probes opposite ends of a monotone layering, then
checks sites forced by any changes in the next batch. The final batch also
handles the middle layer. Reads equals m plus the width after dropping
comparisons inside a layer. Dilworth matching computes both widths. This
counts site observations and excludes planning, transport and storage costs.

The first proposal spaces equal lengths on longest chains. On retries we
shorten frequently used elements with reciprocal weights. Planning stops
after at most attempts proposals or on reaching the target of sequential
plus floor(m / (2 rounds − 1)). Check s.meets_bound to learn whether the
target was reached. The measured s.reads applies even if the search stops
early. No optimality claim for a fixed deadline. The budget must cover the
entire measured worst case before any probe.
