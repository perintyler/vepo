# Forecast distinct byte strings before launch

Count histories exactly with suffix length tables. Draw uniform balanced histories with replacement. At each sampled text compute its exact number of histories by a prefix table. This accounts for empty words, same bytes at multiple sites, and repeated menu entries. Distinct is byte equality. Neither validity nor usefulness follows from distinctness.

```python
from diversity import Menus
from random import Random

d = Menus([[b"", b"x"], [b"", b"x", b"y"]], 1)
assert d.total == 3 and d.multiplicity(b"x") == 2
result = d.forecast(3, Random(41).randrange)
assert result.expected_texts is not None
print(result.samples, float(result.expected_texts))  # exact target 5/3
```

For T histories, bytes w with multiplicity m have mass p=m/T. A batch of b independent histories contains w with probability 1−(1−p)^b. Thus the score (1−(1−p)^b)/p of a random history has mean D, the expected number of distinct texts in the batch. Upper bound U=min(T,b). All score arithmetic is exact, with integers of order b log₂(T+1) bits plus counter precision. Use moderate b. Length tables visit at most L+1 positions per site, with a transition per menu entry and position, including byte comparisons for the prefix table.

Give randrange(T) independent uniform integer draws from [0,T). A seeded generator is convenient for reproduction. With positive precision r and confidence_bits c, stop when the cumulative score reaches 6r²(c+1)U. Probability of returning an estimate with absolute error greater than D/r is at most 2^(−c). This is an unconditional bound for a single invocation. Reaching max_samples without crossing yields None. The bound does not condition on having returned a number. Adaptive retries require their own error budget. No claim covers dependencies or biased agents.

For X=score/U in [0,1] with mean μ, S the running sum, exp(λS−nμ(exp(λ)−1)) is a nonnegative supermartingale starting at one by convexity. Set ε=1/r and λ=ln(1±ε) for each respective tail. At relative error ε in that direction its log is at least S times ln(1±ε)∓ε/(1±ε), at least Sε²/8 by differentiation. The lower tail is impossible at ε=1. Apply bounded stopping at the first crossing or cap and sum the two tails, using 6/8>ln 2. Expected samples are at most (6r²(c+1)+1)U/D by bounded stopping and unit overshoot.

This is a standalone research prototype. See [Dagum et al. on Monte Carlo estimation](https://doi.org/10.1137/S0097539797315306) for general sequential mean estimation.
