# Buying agreement measurements in rounds

Use this offline calculator on independent binary investigations of the same task. Conditional on a task's hidden sign mean x, replies must be independent with that same mean. The population target is the average of x raised to twice the order. A pair measures excess agreement, four replies measure the fourth moment. Neither identifies correctness without additional assumptions.

```python
from fractions import Fraction
from moment_panel import Panel, even_score

plan = Panel(cap=192, rounds=2, bound=Fraction(1, 64))
assert [n for n, tickets in plan.levels()] == [16, 32, 64]
calls = []
def unanimous(widths):
    calls.append(widths)
    return widths

# Deterministic first ticket and unanimous replies for replay only.
score = plan.run(lambda total: 0, unanimous)
assert calls == [(16, 16), (16,)]
assert score > 1
assert even_score(3, 1) == Fraction(-1, 3)
```

For a sampled estimate use a fresh uniform integer in [0, total) via a function such as Random.randrange on an independent generator. Each call to buy is one round. Return one positive count for each requested block, in order. Every block needs new replies. The first block of round one estimates the moment. All remaining blocks extend one prefix used by two screening tests. The calculator handles that reuse. It performs no I/O and dispatches no agents. Repeat on independent tasks and average the signed scores without clipping. Keep zero scores. A dropped expensive panel can bias the result.

The bound is an exact design upper bound on the population moment, positive and at most one quarter. A misspecified bound changes cost and precision while preserving conditional unbiasedness. For even products on one fixed panel use even_score directly. Compare this control before relying on the large-sample scaling of the randomized plan. The default conservative screens can be expensive at finite sizes. Changing boundary_squared to another positive integer retains the identity but can change the rate guarantee.

## Why it works

A level m gate requires the absolute sum at each jm checkpoint to reach j√(m · boundary_squared). The largest level always accepts and level one always rejects. Impossible gates are removed. At a sampled level n use the difference of the two adjacent decisions divided by the level probability. Its conditional expectation over levels and gate streams telescopes to one. Sharing the gate stream preserves both marginal laws. The independent first block averages all products of the prescribed degree by coefficient recurrence. The result can exceed one in magnitude. Sharing has no general variance guarantee.

The vote cap and round count apply per task. No prior on difficulty shapes, performance predictions for real repositories, or guarantees under correlated agents are supplied.
