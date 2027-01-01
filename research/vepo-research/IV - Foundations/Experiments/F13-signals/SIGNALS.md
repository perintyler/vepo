# When can an early diagnostic justify its cost?

A blind recruiter can launch h investigations. Buying an observation leaves m launches, where 1≤m≤h. A channel row is the distribution of observation labels in one possible world. Keep only worlds of positive prior probability. Supply exact fractions, integers or rational strings. For each world reward is nonnegative, zero on the empty set, monotone and submodular on the recruited set. An example is the weighted sequential verification rank after world-specific availability in ALLOCATION.md. There are no per-investigator costs or adaptive results within recruitment.

Use Python 3.13 in this directory.

```python
from fractions import Fraction as Q
from itertools import combinations
from signals import bounds, certificate

edges = [[Q(int(i in edge), 2) for i in range(4)]
         for edge in combinations(range(4), 2)]
pairs = [edges[0]] * 3 + [edges[-1]] * 3
assert bounds(edges, 1, 2) == (2, 1, Q(4, 3))
assert certificate(edges, 1, 2)[0] == Q(6, 5)
assert certificate(pairs, 1, 2)[0] == 1
```

With uniform worlds both observations have two output bits, one bit of mutual information and the same sum of column maxima L=2. In the first, the hidden world is an edge of the complete graph on four investigators. One random endpoint is named. If any endpoint suffices, one informed hire always works. Two blind hires cover five of the six edges. In the second, two fixed pairs reveal a balanced partition bit and a fair coin. Two blind hires can cover the useful recommendations. No monotone submodular reward can gain from buying this second channel at these budgets.

bounds returns L, the sharp additive payoff factor, and a universal submodular upper bound given just L. certificate solves a rational packing LP, returning the sharp fixed-channel factor, primal masses on nonempty label masks and dual masses on tuples of blind allocations. Divide dual masses by the factor to obtain a probability distribution. The factor is a worst-case ratio of informed to blind expected utility over candidate sets and admissible rewards. A factor of one rules out a strict advantage. A higher factor leaves room for one. Estimating an actual benefit requires the actual rewards and distribution.

For a label mask T let c(T) be the largest probability any channel row gives T. For each allocation k of at most h slots with at most m per label, put H(k,T)=1−product over z in T of (1−k_z/m). Maximize the dot product of c with the nonnegative primal masses, subject to their dot product with each H(k,·) being at most one. The dual minimizes total mass with weighted hit probability at least c for every T.

This is a small-instance research implementation. It enumerates all label subsets and full budget allocations and uses dense exact simplex with Bland's rule. Test with

    python3.13 -B research/foundations/test_signals.py -v

from the checkout root. The test independently checks primal and dual inequalities, including partial allocations.
