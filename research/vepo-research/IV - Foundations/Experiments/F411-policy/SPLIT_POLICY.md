# Plan a bounded-action diagnostic investigation

Use this research module when the catalog consists of the disjoint binary refinements in [SPLIT_TESTS.md](SPLIT_TESTS.md). Each active worker evaluates one menu. The number of actions per menu is limited, and workers can use feedback only between rounds. The planner needs the digit budget ceil(radius / (4 noise)) − 1 to be at least the starting catalog size.

```python
from fractions import Fraction
from split_policy import policy_round, policy_width

h = Fraction(1, 32)
noise = h / 68
centers = tuple((2*i + 1)*h for i in range(16))
actions, rounds = 5, 2
width = policy_width(len(centers), h, noise, actions, rounds)

# Simulate the score service. A real service would evaluate each worker's
# prior and actions without telling the scheduler which candidate is hidden.
hidden = centers[11]
def score(test):
    p = test.prior_one
    def value(x):
        return max(2*((1-p)*(1-x)*a + p*x*b) for a, b in test.actions)
    return (value(hidden-h) + value(hidden+h) - 2*value(hidden))/4 + noise

for _ in range(rounds):
    if len(centers) == 1:
        break
    wave = policy_round(centers, h, noise, actions, width)
    centers = wave.narrow(tuple(score(test) for test in wave.tests))
assert centers == (hidden,)
```

Pass scores in test order, even if they complete in another order. Only the surviving centers go into the next round. Individual scores outside the assigned error intervals and impossible joint replies raise ValueError. A wrong answer inside another valid interval can pass both checks.

## How the schedule works

Let L be the digit budget and S the number of allowed actions minus one. For m candidates above S, use groups of d = ceil(m/S) workers. Each group encodes one symbol by activating one worker with one of floor(L/S) positive digits. Rotate all active worker indices together before moving to the next word. Each d consecutive candidates starting at a rotation boundary use each worker once, so no worker has more than S active cases. The word list repeats only after every combination has occurred once. The largest class has size at most ceil(m/d), which fits the action budget.

With at most S remaining candidates, each worker can use a digit in base floor(L/m)+1. Assign consecutive labels by ordinary radix digits. A full round divides the worst class size by the number of distinct words, rounding up. This worst size is monotone in the incoming size in the ordinary radix stage. Binary search therefore finds the smallest constant width for this construction. Some final workers can be idle.

The returned width is sufficient. A different code or group size can use fewer workers. The symbolic calculation avoids listing candidates. Materializing a wave requires the catalog and work proportional to the candidates times the number of digit positions used, plus exact arithmetic. It builds only the current wave. A worker's stored digit list may omit redundant zeros, so use narrow to decode the joint result.
