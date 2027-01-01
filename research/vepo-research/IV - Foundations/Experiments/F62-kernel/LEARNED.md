# Learn and certify weights for uniform text sampling

```python
from learned import Learned
from frontier import Trace
from random import Random

sites = [(b"", b"a"), (b"a", b"aa", b"bb")]
plan = Learned(sites, 2, limit=4, cuts=[1], rank_limit=4, basis_limit=8)
assert (plan.paths, plan.distinct) == (3, 2)

def observe(probes):
    for p in probes:
        yield Trace(((0, 1 << 97, p.text == b"aa"),), p.text)

results = [r.trace.label for wave in plan.waves(observe, Random(62).randrange)
           for r in wave]
assert sorted(results) == [b"aa", b"bb"]
```

Use the [Segments](SEGMENTS.md) language and [ordered observation protocol](FRONTIER.md).
Each unexplored prefix receives one probe drawn uniformly over its distinct texts given independent uniform ranks. The caller gets an original occurrence witness. The [mask and rank interface](SUPPORT.md) is also available as plan.support.restrict(masks) on a nonempty language.

Let f(x) count the paths for text x. Learn a rational function h with f(x)h(x) = 1 wherever f(x) is positive. It can take arbitrary values outside the language. The compiler checks f²h = f on every text before any probe. A failed check supplies a counterexample. A passed check makes f h the exact indicator of acceptance. No training distribution or generalization assumption is involved.

- limit bounds each local deterministic graph in the segmentation.
- rank_limit caps the size of each square table of reciprocal values used for interpolation.
- basis_limit caps the number of independent prefix rows per layer in each verification pass.
- Exceeding any of these caps raises OverflowError. A cap failure does not imply that no small alternative representation exists.

The support object reports rounds of verification, queries counting distinct words used for reciprocal evaluation, final table sizes in ranks and final verification basis sizes in widths. These statistics exclude the cost of graph operations and rational arithmetic. A single query can require a full graph pass. The compiler also caches membership values, transitions and suffix counts. The caps do not bound total memory. LearnedSupport can be used directly with fixed-length topologically ordered frontier graphs.

The verifier tracks path rows x and candidate rows y at actual prefixes. With a and b their respective inner products across two prefixes, a + (a+a²)b gives the Gram kernel of x, x⊗y and x⊗x⊗y together. This avoids building explicit squared graphs. All three components vanish if the path row vanishes, so missing byte transitions can be omitted. At the last layer the compiler compares f²h with f and retains f h. Earlier masks and ranks are evaluated by signed linear combinations. Individual transition coordinates need not be probabilities.
