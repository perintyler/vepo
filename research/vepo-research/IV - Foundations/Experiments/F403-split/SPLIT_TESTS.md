# Capacity of noisy diagnostic comparisons

This offline model asks which of several possible refinements of a binary diagnostic took place. A candidate with center t has two equally likely readings with posterior probabilities t and 1−t of state one under a uniform reference prior. The refined diagnostic splits the first reading evenly into t−h and t+h. All candidates share radius h. Their intervals must have disjoint interiors inside [0,1].

A worker picks a prior and a finite menu of actions with rewards in [0,1]. It observes the refined diagnostic's optimal reward minus the original's, up to absolute error δ. Each round gets the previous rounds' answers. Inputs are integers or fractions.

```python
from fractions import Fraction
from split_tests import make_split_test, split_capacity

h = Fraction(1, 20)
noise = h / 12
assert split_capacity((3, 1), h, noise) == 8
assert split_capacity((1, 3), h, noise) == 7

# Assign one worker a question separating the middle candidate from the others.
test = make_split_test((h, 3*h, 5*h), (0, 2, 0), h, noise)
assert test.decode(2 * test.spacing - noise) == 2
assert test.decode(noise) == 0
```

Use test.prior_one and test.actions to define the question. Each action gives its payoffs for states zero and one. The decoder returns the assigned digit, which may identify a group. An out-of-range answer raises ValueError. Errors beyond the assumed bound could map to a different valid digit.

## Exact budget

A decision menu defines a convex piecewise-linear function of the reference posterior with total slope increase at most two. A candidate's reward difference is one quarter its centered second difference with step h. The disjoint intervals therefore give nonnegative differences summing to at most h/2. The adversary can group the scores in intervals of width 2δ, including zero in the first interval and each positive boundary in the lower interval. The resulting integer labels have sum at most L = ceil(h/(4δ))−1.

Conversely every such digit assignment is feasible. Choose spacing s strictly between 2δ and h/(2L) for positive L. Place a slope increase 4s times digit divided by h at each center. The sum is less than two. The constructor chooses a prior to keep the left and right endpoint payoffs in range. The upper envelope of the actions has those slope increases, giving gaps exactly s times the digits. It needs one more action than the number of nonzero digits.

## Counting with feedback

Work backward from continuation capacity C = 1. In a round of q workers each answer word can occur at most C times. Buy the least costly words by total digit sum with pooled budget qL. Full layers are symmetric. In a partial layer balance the coordinate sums by moving one unit from a high coordinate to a low coordinate when they differ by at least two. If all such moves were blocked by the C-copy limit, fixing the other coordinates would give a nonincreasing sequence of multiplicities as the high digit increases. Its total could then be no higher than the low digit's. Hence balancing succeeds and the pooled count is attainable.

Through total degree t the word count with copies is C times binom(q+t,q), costing C times binom(q+t,q+1) per worker. The implementation finds the largest complete layer and spends the remainder on the next one. Binomial evaluation stops at the relevant budget or count threshold.

Capacity counts candidates, including the geometric limit floor(1/(2h)). It assumes unrestricted finite menus and independent choices of prior per worker. It does not generate a complete strategy tree, budget the cost of evaluating an action menu, or infer real channel probabilities.
