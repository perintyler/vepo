# Exact two-success planning under a deadline

Use this optimizer to measure how much a deadline or scheduling heuristic costs on a small gate. It accepts 2 to 12 checks and the complete row counts described in [PAIR_GATE.md](PAIR_GATE.md). Execute the result using the conditional substitution rule in [ROUND_PLAN.md](ROUND_PLAN.md). All checks take one worker for one round. The same empirical risk definition applies.

```python
from fractions import Fraction
from round_optimum import optimum
from round_plan import schedule

# A singleton at 0 and every nonconsecutive pair on the path 0..4.
rows = ((1, 5), (5, 1), (9, 1), (17, 1), (10, 1), (18, 1), (20, 1))
fast = schedule(5, rows, workers=2, limit=2)
exact = optimum(5, rows, workers=2, limit=2)
assert exact.optimal_sequential_risk == 0
assert exact.risk == Fraction(1, 11)
assert fast.risk == Fraction(3, 11)
```

The deadline alone forces one additional unresolved case in these eleven rows. The faster scheduling heuristic leaves two more unresolved. Future workloads can differ. A gate still needs a final observation if the inspected checks do not decide it.

## Why reverse the rounds?

The final omission on a row with no successes is the root of a tree. Other checks must run strictly before their parents. Each parent link incurs the count of the corresponding exact pair. Choosing the root avoids its singleton cost.

Start at a candidate root and add groups in reverse time. Each new group contains at most the worker count. A check in this group can choose any previously added vertex as parent. Select the cheapest such link independently. Only the set already built and the number of remaining rounds affect the next step. Cache the minimum cost and a witness group for each state, sharing the cache across roots.

The search is exponential. A conservative time bound after reading counts is proportional to the round limit times the square of the width times three to the width. When the fast scheduler already attains unrestricted risk, or only one round is available, its answer is exact. The output's `original_rounds` describes the starting sequential optimizer. The returned batches use the shortest schedule for the selected optimal tree. This does not break risk ties by shortest duration across different trees.
