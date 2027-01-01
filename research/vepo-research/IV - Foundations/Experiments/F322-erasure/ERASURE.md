# Estimate the risk of leaving one check out

Use this offline estimator when each historical run is missing **one uniformly random check**. Missingness must be independent of all outcomes. Keep the missing index and every other outcome. The rule is a fixed family of conflict masks. A conflict exists if any edge mask is fully active. The target is an index to omit in a future run.

```python
from erasure import estimate
from random import Random

# Repeated examples of the two possible erasures of the complete mask 0b10.
rows = ((0, 0b10), (1, 0b00)) * 500
out = estimate(2, (0b11,), rows, target=0, rng=Random(322))
assert abs(out.mean - 1) < 0.2
```

This balanced fixture illustrates the computation. For statistical use supply iid rows and fresh independent randomness. Inputs can be dependent within a row. Every entry is a pair of missing index and observed active mask with the missing bit cleared. A selectively skipped check, unrecorded identity, or different missingness process invalidates the estimator.

The mean estimates the probability that changing the target alone could change the decision. That is the probability of needing another check after observing the others. The other fields report the raw sample second moment, proposal count and evaluations of the rule on hypothetical masks. An individual estimate can be negative or exceed one. Clipping introduces bias. The mean alone gives no confidence guarantee or permission to skip checks. For actual decisions use explicit verification, for example the resolver in [OMISSIONS.md](OMISSIONS.md).

## Why sampling works

Evaluate two monotone rules with the target forced on and off, then subtract. Each rule is a function g of m other bits. The target acts as a spare location in a uniform erasure among m+1 locations. If another bit is erased, the two possible values identify an edge of the Boolean cube. If the target is erased we know the entire vertex. Assign signed estimates to edges and vertices so their average at each vertex equals g there.

The implementation starts with the average of g at an edge's endpoints. A random walk supplies a correction. Write s for the ceiling of √m, σ for the parity sign, and ψ for (2 times active count minus m)/s clipped to [0,1]. Give each upward edge signed current (sum of g minus sum of ψ at its endpoints)/2. Orient negative currents in reverse. Each vertex also drains 5s. To estimate the multiplier at a vertex, walk backward along incoming currents or stop with a signed value. The stop weights split into a part computable from the active count and g, plus half a unit per incident edge where g changes. One integer draw proposes a stop, edge crossing or move, with rejected draws staying in place.

In expectation the corrected net flow at x equals (m+1)σ(x)g(x). Multiplying the observed contribution by the parity sign removes the orientation. Averaging over the missing identity recovers g(x). Walks need order √m expected proposals and use only the supplied rule on hypothetical outcomes. This avoids constructing the whole cube. The unbiasedness statement concerns the uncapped procedure. The prototype raises an error on exhaustion and does not return a partial average. Conditioning on completion or selectively rerunning failed estimates can distort results.

Limits are 2 to 4096 inputs, 4096 edges, 16384 rows, 100000 proposals and four million edge tests charged at the full edge count per evaluation. Supply tuples, integer masks and a Python Random instance. The synthetic example uses a fixed seed for reproducibility.
