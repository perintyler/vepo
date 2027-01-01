# Reserve a check for a quota decision

A gate requires at least `quota` active inputs. You can inspect all but one before a deadline. A final check costs another round if the outcome is still ambiguous.

This offline planner assumes that for each **ordinary** check, the exact joint distribution of all inputs except that check is uniform over binary outcomes. A **special** check has no such guarantee. There is at least one of each. The mask `special` marks those checks with a one. This strong assumption refers to entire joint tables, even when the planner can avoid materializing them. Fair individual bits or matching sample frequencies are insufficient.

```python
from fractions import Fraction
from random import Random
from quota import balanced_omission, resolve, strategy

width, special, quota = 4, 0b1010, 2
s = strategy(width, special, quota)
assert s.regret == Fraction(5, 24)
assert s.switch_after == 0 and s.switch_probability == Fraction(1, 6)

# Draw privately before inspecting the row. Fixed seed only for replay.
rng = Random(339)
reserve = rng.choice([1 << i for i in range(width) if special >> i & 1])
row = 0b0101  # synthetic outcomes, exposed only as needed
hits = (row & (special ^ reserve)).bit_count()
omit = reserve
if hits == s.switch_after:
    p = s.switch_probability
    if rng.randrange(p.denominator) < p.numerator:
        ordinary = ((1 << width) - 1) ^ special
        omit = ordinary & -ordinary
answer = resolve(width, quota, omit, row & ~omit)
if answer is None:
    answer = resolve(width, quota, 0, row)
assert answer is True

# A separate gate permits a deterministic strategy using the ordinary checks.
assert strategy(5, 0b10101, 3).ordinary_first
assert balanced_omission(5, 0b10101, 3, 0b00010) == 0b10000
```

First reserve one uniformly chosen special check. Inspect every other special check. If the active count equals `switch_after`, switch with the indicated probability to omitting an ordinary check instead. Any fixed ordinary choice works. Finish all checks except the omission. A switch requires inspecting the reserve. Stop earlier if the answer is forced. Always obtain the remaining outcome when `resolve` returns None.

If `ordinary_first` is true, another optimal option is to inspect every ordinary check first. Pass only the active ordinary mask to `balanced_omission`, then inspect all special checks except its returned one-bit mask. A false flag leaves other deterministic methods open.

## Guarantee

Regret is the worst extra probability of needing a final check compared with an adaptive planner knowing the workload law. The law is fixed before randomization. The guarantee cannot certify a particular outcome. Width is 2..4096. Work uses a linear number of arithmetic steps with integers of order width bits, including the exact binomial counts. The ordinary-first assignment ranks the observed mask among masks of the same weight, so it needs no lookup table.

Let k count special checks, m count ordinary checks and r be one less than the quota. At uniform inputs every policy leaves C(width−1,r) unresolved pairs. A different admissible law changes mass by opposite amounts at the ends of each ordinary edge. Only pairs along special coordinates alter cost. With j inspected special successes at most C(k−1,j) C(m,r−j) unresolved pairs can remain along special axes. A randomized reserve realizes this bound at every j. To minimize worst excess, reduce the count only when an end layer exceeds its neighbor. Divide the excess by k+1 to get the reduction. This gives the switch probability in the code, including a half split when k=1.

If no reduction is needed, the deterministic assignment distributes omissions cyclically, reversing direction on alternate layers. When adjacent ordinary cohort sizes add to a multiple of k, their combined assignments use every special coordinate equally often. The resulting risks equal those of uniform random reserve for every compatible law. This arithmetic certificate can miss deterministic strategies that make further adaptive choices within the special checks.
