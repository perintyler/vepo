# Planning from uncertain line identities

Use only for the deletion model. Positions are zero-based source occurrence names. Tokens compare by exact equality. An embedding chooses increasing source positions spelling the observed target. Each guard requires two names to survive as neighbors. A candidate investigation is eligible when all its guards hold on the same pre-state. Coverage means at least one candidate is eligible.

```python
from random import Random
from guards import Histories, any_edge, select

source, target = "aaaa", "aaa"
left, right = (0, 1), (2, 3)
assert Histories(source, target).count == 4
assert Histories(source, target, [left, right]).count == 0
assert any_edge(source, target, [left, right]) == 4
choice = select(source, target, [[left], [right]], 2, 8, Random(7))
assert choice.choices == (0, 1)
```

The table counts all embeddings of target prefixes in source prefixes. Skip is forbidden at mandatory endpoints. Taking a position is forbidden inside any required edge. Unranking uniformly chosen integers gives uniform conditional histories. For exact coverage by single edges, any_edge subtracts embeddings avoiding every edge. It tracks the previous matched position. Cost is O((n+g)(m+1)) integer operations for source length n, target length m and g edges. The prefix table takes O((n+1)(m+1)) integers. Counts can be exponentially large.

For general candidates call select with an explicit number of draws per nonempty candidate and a generator exposing randrange. A sample conditioned on candidate i gets weight equal to its support count divided by draws and by the number of eligible candidates in the sampled history. This corrects overlaps. Greedy selection uses those weights, breaking ties by input order and stopping at zero estimated gain. The returned support counts and population are exact. Estimated hits are a noisy objective in units of histories. Estimation after selection can be biased.

Under a **uniform distribution over embeddings**, let h be slots, M candidate count, d a positive integer and c confidence bits. With independent uniform draws use draws_per_candidate(M,h,d,c). With probability at least 1−2^(−c), true coverage of the returned set is at least (1−1/e−2/d) times the best h-set. For each fixed set, the sum before dividing by draws is unbiased for draws times its coverage. Each independent summand is bounded by OPT, the best h-set coverage. The total variance is at most draws times OPT². Bernstein's inequality and a union bound over all sets of size at most h give uniform additive error OPT/d. Apply greedy coverage to the sampled objective. OPT zero is trivial. The small seeded example illustrates the API only.

Use this to prioritize checking named preconditions. It cannot authenticate a historical name, prove edit independence or authorize a change. The selected events can overlap, a nonuniform history process can change their value, and a path with insertions may still accidentally look like a subsequence. Provider reads and final parser checks remain separate.
