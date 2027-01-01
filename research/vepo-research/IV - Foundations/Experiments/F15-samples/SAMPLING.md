# Estimation with partial observation

An episode draws one binary productivity vector. Episodes are independent with the same law and sampling is independent of productivity. The target is the probability that at least one member of a specified team succeeds. To score many possible teams on the same episode, count a draw as a hit only if the observed member was productive and belongs to the team being scored. Never treat a missing observation as zero.

## Half coverage

Take d distinct positions uniformly without replacement from 2d candidates. Use half_table(d). Scores lie in [0,2]. At d≥52 worst absolute bias is 1/(4d−1), optimal for count scores in [0,2] that return zero for no observed hits. The smaller cases use a linear adjustment with bias at most 1/(2d). These are one-episode bias guarantees. Clip the final mean if necessary. Clipping each score changes the statistical guarantee.

From this directory with Python 3.13 use

```python
from fractions import Fraction as Q
from sampling import estimate, half_table

scores, bias = half_table(64)
histogram = [0] * 65
histogram[0], histogram[1], histogram[2] = 70, 20, 10
mean, span = estimate(scores, histogram)
assert bias == Q(1, 255)
assert mean == Q(20, 100) * (2 - 2*bias)
assert span <= 2
```

For m independent episodes, A prespecified teams, and failure probability δ, add span times sqrt(log(2A/δ)/(2m)) to the bias to bound absolute error simultaneously by Hoeffding's inequality. Maximizing over those estimates costs at most twice this error in true success probability.

## General coverage

score_table(N, d) instead requires d independent uniform index draws **with replacement** from N candidates per episode. Count repeated positions with multiplicity using the same binary outcome. The default Fejér order requires d+1 ≥ ceil(sqrt(40N)). It provides downward bias at most 1/40. A smaller explicit order may give little information.

The default general construction can have enormous score range. Inspect max(scores)−min(scores) before spending effort on gathering observations. For example N=64, d=50 gives range above 10^12. This construction illustrates sample complexity. Use direct observation if complete data are available.

Run tests from the checkout root.

    python3.13 -B research/foundations/test_sampling.py -v
