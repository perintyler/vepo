# Verifying dense changes in two batches

Use `density_guard` on an immutable pair of ordered change masks. A mark
on A at index i conflicts with any mark on B at j ≤ i. An empty pair has
both bits clear. The `empty` estimate bounds how many such pairs to plan for
on conflict-free inputs. It controls the schedule only.

```python
from density_guard import inspect, quote

data = {"A": (True,)*4 + (False,)*4, "B": (False,)*4 + (True,)*4}

def probe(sites):
    return tuple(data[s][i] for s, i in sites)

limit = quote(8, empty=0)
assert limit == 10
result = inspect(8, 0, probe, budget=limit)
assert result.cut == 4
```

The callback receives a tuple of zero-based sites in each batch and must
return one boolean per site in order. Bind all replies to the same versions
and site order. The caller is responsible for that binding and for truthful
values. The receipt lists sites in read order.

* A cut k certifies B clear below k and A clear from k onward. Zero is a
  valid cut. Check `result.cut is not None` before allowing reuse.
* A witness gives two observed marked indices (i, j) with i ≥ j.
* A deferred decision needs independent verification. The estimate may have
  been too low or an unobserved conflict may remain. Never infer safety
  from a missing witness.

Any safe input within the estimate is certified. Setting the estimate to
the full size covers all safe inputs. The cap is enforced before each batch.
It excludes preparing and validating the site masks. The planner uses
integer arithmetic and the reader takes linear space and linear work in the
number of pairs, apart from callback cost and integer arithmetic.

## Why the opening has gaps

For c surplus reads and D one more than the empty allowance, the maximum
chain length is 3c plus twice the sum of positive terms c−D, c−2D, ...
First buy c B sites on the low side and c A sites on the high side. Leave
up to c untouched pairs in the center. After each D purchases outward,
leave another gap shorter by D. Shorten the gaps when the size is smaller.
One position needs only one initial read.

Sweep possible cuts. Each observed clear A below the cut or clear B at or
above it would require an empty pair. Discard cuts exceeding the estimate
or contradicting a mark. The surviving cuts bound how far the last A and
first B can extend. The second batch covers the corresponding B prefix
and A suffix. Before returning a cut the reader checks every required zero
directly against the replies. A forecast error cannot authorize reuse.
