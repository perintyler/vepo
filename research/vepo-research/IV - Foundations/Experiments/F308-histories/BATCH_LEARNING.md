# Choose a batch from historical outcomes

Run with research/foundations on the Python import path. A row is a complete run of all potential checks. Bit i is one for a positive outcome of check i. Use the same monotone read-once rule format as [the batch planner](CERTAINTY.md). A batch succeeds when its observations determine the rule under every completion of the remaining bits.

```python
from batch_learning import learn

# In this synthetic log the first two checks often succeed together.
rows = (3,) * 360 + (4,) * 280 + (0,) * 152 + tuple(range(8))
choice = learn(("any", 0, 1, 2), 3, rows, 2, model="joint")
assert choice.batch.selected == (0, 2)
assert choice.chosen_lower > 0.74
assert choice.regret_bound < 0.125
```

Fix the rule, budget, model and sample size before seeing outcomes. Rows must be iid draws from the same population as the next run. A historical log with missing checks, repeated builds of one change or policy drift needs its own sampling analysis. This tool performs no checks.

* `joint` allows dependence among checks in a row. It maximizes empirical certification probability by enumerating every batch with packed bit operations. Ties favor earlier index tuples. The candidate count measures batches. Pruning must be zero.
* `independent` assumes independence among all checks in a row. It fits empirical marginal probabilities and invokes the planner with optional fractional pruning tolerance `epsilon`. It clips zero and one to distance 1/(h+1)² from the boundary for h histories. The reported smoothing error bounds the score change of any batch by coupling the affected observed bits. Correlation can reverse the ranking even with unlimited data.

`batch` reports probabilities and an optimization bound under the fitted model. With probability at least 1−`delta` (default 95% confidence), the actual chosen certification probability is at least `chosen_lower` and the best true probability at this budget is at most `optimum_upper`. Their difference bounds regret. This coverage applies to a single prespecified analysis. Use a simultaneous correction when comparing multiple analyses.

For any fixed batch the empirical score before smoothing has exponential moments bounded by those of an average of h iid Bernoulli successes. In independent mode, permute each column independently. The fitted score is the conditional expectation of the permuted sample average, and the permutations preserve the unconditional law. Apply Jensen's inequality. In joint mode use the original rows directly.

Invert the one-sided binomial Chernoff bound. Protect against selecting any of the M possible batches with tail allowance delta/(2M) for the chosen failure rate. For the best success rate, use delta/2 for a single fixed population maximizer. Its fitted score is at most the planner's upper bound. Widen both estimates for smoothing. The implementation uses rational upper bounds on the log penalties and rounds square roots outward. For empirical q and true p≥q it uses the lower bound max(2(p−q)², (p−q)²/(2p(1−q))) on Bernoulli relative entropy, obtained by integrating the second derivative in q. The resulting bounds may be loose on short histories.

Supply a tuple of 1 to 65534 integer masks of width 1 to 64 and exact Fraction tolerances. The planner limits apply in independent mode. Joint mode caps enumeration at 100000 batches and rejects estimated packed work over four million units. One unit counts one 64-row block per leaf or potential gate input in a winning mask for one extremal evaluation. Use `limit` to lower the candidate cap.
