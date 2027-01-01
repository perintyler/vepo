# Choosing one simultaneous batch

Use `certainty.plan` to select checks **before** observing their results. The objective is the probability of proving either outcome after the batch. A proof means every possible completion gives the same answer. An unobserved bit is still unknown even when its prior probability is very small.

```python
from fractions import Fraction
from certainty import plan

# Either pair can prove success. All four bits are independent.
rule = ("any", ("all", 0, 1), ("all", 2, 3))
priors = tuple(Fraction(x, 10) for x in (8, 9, 3, 4))
batch = plan(rule, priors, 2)
assert batch.selected == (0, 1)
assert batch.probability == Fraction(72, 100)
assert batch.forced_false == 0
assert batch.upper_bound == batch.probability
```

## Inputs

* Provide independent probabilities of true as a tuple of proper positive `Fraction` values below one. Use one integer leaf index per check. Every index must occur exactly once.
* Each gate is a tuple containing an operation and two to four child rules. Use `"all"`, `"any"` or a tuple of nonempty winning bit masks. A mask is satisfied when all its listed children are true. Any satisfied mask wins. Bit zero denotes the first child. For example `((3, 5, 6), 0, 1, 2)` takes a majority of three inputs.
* The integer budget is the exact number of observations. Costs are equal. The planner returns indices only and runs no external commands.

## Guarantee

The result's `forced_true` and `forced_false` probabilities are disjoint. Their sum is `probability`. By default the result is exact. Pass a positive `epsilon` such as `Fraction(1, 20)` to permit pruning. The returned selection still achieves its stated probability exactly under the supplied model. The unknown optimum lies between that value and `upper_bound`. The selection achieves at least `1 - epsilon` times optimum.

A subtree table lists achievable probability pairs at each probe count. Monotonicity lets us evaluate every unknown as false to measure forced truth, and as true to measure forced falsehood. Disjoint subtrees give independent outcomes. With all other choices held fixed the final score is a nonnegative affine function of each pair. Keeping the upper convex hull vertices therefore suffices, each with an actual selection. In approximate mode a removed vertex is replaced by one with at least as much forced-false probability and a controlled decrease in forced-true probability. The outside score loses at most that same factor. Multiplying the worst measured factors, once per gate, gives the upper bound. Each factor is at most `1 + epsilon / gate_count`.

## Limits

The implementation accepts up to 64 leaves, denominators of at most 32 bits for priors and epsilon, and `0 <= epsilon < 1` as a Fraction. The `limit` parameter bounds candidate combinations generated at internal gates before pruning. It defaults to 100000 and can be decreased. The `candidates` field reports this count. Malformed inputs and an exceeded limit raise ValueError. Exact frontiers can grow exponentially. Shared prerequisites, repeated variables, dependent outcomes and learning the priors are outside the model.
