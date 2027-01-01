# Plan inspections with one missing history table

Suppose each input is a binary check and a conflict occurs when all checks of any edge are active. One check will remain unobserved after the inspection budget is spent. Minimize the worst increase in probability of needing that final check, relative to an adaptive planner that knows the true workload law.

```python
from fractions import Fraction
from insurance import plan
from omissions import resolve

# Three checks. A conflict requires at least two active checks.
edges = (0b011, 0b101, 0b110)
result = plan(edges, (None, (1, 1, 1, 1), (1, 1, 1, 1)))
assert result.regret == Fraction(1, 4)

# Replay one candidate on a synthetic row. In use draw one candidate
# according to its probability before inspecting any inputs.
row = 0b110
node = result.choices[0].tree
active, unseen = 0, 0b111
while node is not None:
    bit = 1 << node.index
    unseen ^= bit
    active |= row & bit
    node = node.on if row & bit else node.off
answer = resolve(3, edges, unseen, active)
if answer is None:
    # The inspections did not decide the rule. Obtain the remaining bit.
    answer = resolve(3, edges, 0, active | (unseen & row))
assert answer is True
```

Supply a tuple of n tables. Table j omits zero-based bit j and packs all higher bits down by one. Entry x is the count of that packed outcome. Exactly one table is None. The counts must describe **exact marginals of the same population** with equal positive totals. Separate noisy samples can give inconsistent or misleading tables. Arbitrary correlations within a row are allowed. A logically possible completion still matters for verification even if assigned probability zero.

The plan lists one or two choices. Draw once, independently of the row. Each tree specifies n−1 distinct checks, including padding if a conflict can already be decided. Use the on branch for an active check. Each choice's risks are the probabilities of remaining undecided in two extreme scenarios. The optima field gives the best risks with each scenario known. The mixture's excess over those optima is equal at both ends. The dual weight on the second scenario gives the same excess as a lower bound against every plan, by minimizing weighted costs and subtracting the weighted optima. Regret measures excess risk. It grants no permission to accept an unresolved change.

## Why two scenarios suffice

Within each slice of the bit whose table is missing, known counts specify sums on every edge of a cube. Fixing one vertex determines the rest, with an offset that changes sign at each step. Check all edge equations and bound each slice's offset by nonnegativity. Pair the two lower offsets and the two upper offsets. Each undecided leaf contains two adjacent rows. Their offset terms cancel unless the remaining check is the slice bit, in which case only the sum of offsets matters. Hence each tree's risk lies on a line between the two scenarios.

The implementation builds the lower envelope of these lines for every partial assignment. Merge the child breakpoints for each possible next check, then keep the cheapest pieces across checks. Subtracting the chord joining the optimal endpoint costs gives a concave function. At its maximum, one flat piece or a mix of two adjacent pieces gives a constant excess. The worst excess against any compatible law occurs at an endpoint by convexity.

This exponential offline calculation accepts 2 to 8 checks, at most 256 edge masks, and counts from 0 to 2^63−1. There are at most 3^n partial assignments. An envelope at k remaining checks has at most 2^k+1 pieces because slopes are multiples of one common width times signed counts of at most 2^(k−1) unresolved pairs. The implementation retains whole envelopes for this bounded range.
