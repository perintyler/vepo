# Two inspections on each independent task

Use the same [source layout and assumptions](SIGNED_PROBE.md) as the signed sampler. The target is the average squared conditional sign mean. Each new task has its own stable grid of 8^d potential trial labels. All trials share a mean given the task state, and independent sources can each touch at most four symbols per axis. A source spanning a fifth symbol invalidates this guarantee. This calculator assumes a verified declaration. For explicit Vepo trials, check each ordered map with signed_probe.audit.

```python
from pair_design import optimize

design = optimize(3, 729)
low, high = design.bounds()
assert low == high
seen = []
def inspect(indices):
    seen.extend(indices)
    return False, False

# Arithmetic replay only. The default draws independent random tickets.
value = design.sample(inspect, draw=lambda n: 0)
assert len(set(seen)) == 2
```

Freeze a design before sampling. Run sample once on each of the specified number of fresh independent tasks and average the results without clipping. The callback receives a tuple of two distinct zero-based grid indices. Return the two Boolean labels in that order. A constant design needs no labels. A single observation can be negative or exceed one.

## What the certificate means

For coefficients a, the entry a₀ is a constant. At positive distance h the pair weight is aₕ. One sample chooses a distance proportional to its absolute weight, draws a uniform pair differing in exactly that many axes and scales by the total absolute nonconstant weight with the chosen sign.

The upper endpoint bounds expected absolute error of the average under the model. It adds the largest absolute corner value of the polarized polynomial to the sum of the absolute nonconstant coefficients divided by the floor of the square root of the task count. The first term bounds source bias using the two local eigenvalues 3/7 and −1/7. The second bounds standard deviation. The lower endpoint certifies a lower bound on the minimum of this particular design objective. It does not bound every estimator's error. Equality certifies optimization of that objective.

The rational solver stops after at most the requested number of pivots. More pivots can improve a loose certificate. The verifier recomputes the corner matrix and checks dual constraints independently. Planning stores O(d²) rational entries and uses O(d³) operations for the matrix plus O(d²) per pivot. Integer bit lengths can grow. No timing guarantee or inference about agent correctness is implied.
