# Checking alternative pairs on a saved Delta

Each row has four syntax probes. A probe passes if its file's fault flag agrees with the expected flag. The row passes if both probes in the first pair pass or both in the second pair pass. The caller fixes the ordered panel independently of the worker. The worker can summarize its prior observations in a few bits for the **entire panel**.

```python
from alternatives import Probe, Source, advise, limits, verify

paths = ("a.py", "b.py", "c.py", "d.py")
panel = (tuple(Probe(Source("a" * 64, path)) for path in paths),)
flags = dict(zip(paths, (True, False, False, False)))
labels = (tuple(not flags[path] for path in paths),)
hint = advise(labels, 4)
checked = verify(panel, 4, hint, lambda delta, names: {k: flags[k] for k in names})
assert checked.passed == (True,)
assert limits(1, 4) == (3, 1)
```

For saved inputs use actual full Delta IDs and ordinary nonexecutable Python paths. Omit the callback to use the Vepo syntax adapter from the assigned Slot. It expects one Boolean per requested path. Failures propagate. Only use trusted readers. The example reader is an in-memory fixture. Repeated sources share raw fault flags keyed by both ID and path within a call. Expectations are compared separately. A row's result says nothing about runtime behavior.

| Maximum feedback rounds | Maximum logical positions on t rows | Hint bits |
|---|---|---|
| 1 | 4t | 0 |
| 2 | floor(10t/3) | 2 |
| 3 | floor(37t/12) | 3 |
| 4 | 3t | 1 |

Use 1 to 4096 rows. Each wave may make multiple calls grouped by ID and chunked at 64 paths. Logical positions count before alias elimination. A bad or stale hint can raise `Rejected` before an over-budget wave. Every returned result is forced by the observed labels. A false row is a valid result. One hint need only identify a feasible schedule. The worker minimizes logical cost given agreement bits, with no charge here for obtaining those bits. This is useful when observations already exist or independent checking is the bottleneck. Rereading every input to get the advice can increase total work.

## Why an affordable schedule exists

Order a row as a,b,c,d with the pair order and bit order set by the schedule. Four rounds use short-circuit evaluation in forward or reverse order. Combined cost is at most six. Two rounds either test a pair then the other as needed, or test a,c then companions of ones. Three rounds start with a and on zero test c then d as needed. On one, the late strategy reads b then c,d together if necessary. The other strategy tests b,c together then d if necessary.

In the schedule order in `alternatives.py`, weight the two-round choices by (1,1,2,2), the three-round choices by (1,1,1,1,2,2,2,2), and the others uniformly. Over the sixteen row patterns the largest weighted sums are respectively 20 and 37. Sum over rows and select a minimum-cost schedule, which costs at most the rounded weighted mean. The verifier reads only its own requested positions. The hint cannot supply an unchecked answer.
