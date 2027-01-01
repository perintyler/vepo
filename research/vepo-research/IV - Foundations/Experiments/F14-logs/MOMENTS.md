# What small-team logs can certify

Choose k of n investigations to maximize the probability at least one is productive. The productive set is drawn from one common distribution regardless of the choice. Logs supply exact intersection probabilities for every group of at most d investigations. No assumptions of independent failures, equal quality or parametric structure. With independent success the top k marginal probabilities already suffice. This module addresses arbitrary dependence.

From this directory with Python 3.13 try

```python
from fractions import Fraction as Q
from moments import recommend

worlds = [0b0011, 0b0011, 0b0100, 0b1000]
def joint(indices):
    return Q(sum(all(w >> i & 1 for i in indices) for w in worlds), len(worlds))

team, lower, upper, fraction = recommend(4, 2, 2, joint)
assert (team, lower, upper, fraction) == ((0, 2), Q(3, 4), Q(3, 4), 1)
```

Indices start at zero. Provide exact rationals. The caller must establish that inputs are mutually consistent. The returned interval is for the chosen team's success probability. The last number guarantees a fraction of the optimum for someone who knows the entire distribution. Use this exhaustive planner only for small n. It requests every intersection through degree d and evaluates every k-team. Run tests from the checkout root.

    python3.13 -B research/foundations/test_moments.py -v

For d=k inclusion-exclusion is exact. Otherwise a degree-d Chebyshev polynomial g is zero at zero and lies between the reported fraction and one at every possible positive success count. The expected binomial coefficient of order i in the count equals the sum of i-way intersections. Forward differences therefore give computable scores. Maximizing a lower bound that is everywhere within a factor of the true payoff gives that factor relative to the optimum.

The worst possible guarantee from these logs, allowing arbitrarily many candidates, is of order min(1,d²/k). This is a selection bound. To see the limitation, partition candidates into many k-blocks. In the ordinary event there is a single uniform productive candidate in one hidden block. Add rare events in which many blocks can succeed together. burst_model returns probabilities p and signed coefficients c for these events. Each event has unnormalized mass 2|c| against ordinary mass one. Ordinary blocks activate independently by fair coin. The hidden block activates iff c>0. Each activated member succeeds independently with probability p. Normalize the masses. All order-d logs coincide across choices of the hidden block even for groups spanning blocks.

This mathematical stress test assumes exact population probabilities. Directly substituting noisy frequencies into alternating sums can give meaningless scores. Neither observed code activity nor a syntax pass automatically measures productivity.
