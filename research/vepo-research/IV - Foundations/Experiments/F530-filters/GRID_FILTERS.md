# Comparing panel sizes on a shared grid

Use the [signed probe assumptions](SIGNED_PROBE.md) and its source audit for explicit layouts. A task supplies stable Boolean trial labels at positions in an eight-symbol grid. Given the hidden task state all signs must have common mean x. The target is the population mean of x². Each independent source may influence at most four symbols per axis. The functions here assume that promise and accept implicit layouts.

```python
from grid_filters import design

full = design(8, "full")
window = design(8, "window")
assert (full.draws, window.draws) == (11, 5)
assert window.bias > full.bias
positions, labels, value = window.sample(
    lambda unique: {i: False for i in unique}, cap=5, draw=lambda size: 0)
assert len(labels) == 1
assert value == window.score(positions, labels)
```

The example uses a fixed draw for replay. For sampling use independent uniform draws, the default. The callback sees distinct zero-based indices in first occurrence order and returns a dictionary with exactly one Boolean per requested index. For Vepo targets retain the ordered immutable trial map with the receipt. Use one fresh sample per independent task and average scores without clipping. If the proposed count exceeds cap, sampling fails before any draw.

## Choosing a filter

* **full** uses every local eigenspace. Its population bias bound is 1/3^d. This uses normalization by the exact row sum. The earlier signed probe instead divides by 1+3^d.
* **window** retains the highest counts of constant axes accounting for at least half the normalization. Its bias bound is at most twice that of full.
* **signed** combines local eigenspaces with positive and negative weights in blocks of six axes. Its asymptotic draw growth is slower, but check finite bias and draw counts for your chosen dimension.

The reported bias bounds absolute error in expectation. With N tasks, a conservative bound on expected absolute error of the average is bias plus the square root of second_bound(draws)/N. Choose a plan before seeing labels. The number of draws is one plus the ceiling of the root second moment of a single pair. This rule keeps the contribution from repeated pair positions bounded. It does not minimize expected work for a specified tolerance.

A kernel entry depends only on Hamming distance. The calculator computes all entries, checks their squared average against an independent spectral calculation, and weights all draw-position pairs including repeated indices. Planning uses O(d²) arithmetic operations with growing integer sizes. With u unique drawn indices the direct scorer uses O(d u²) digit operations and storage linear in d plus the draw count. A finite mathematical budget can still exceed practical resources.
