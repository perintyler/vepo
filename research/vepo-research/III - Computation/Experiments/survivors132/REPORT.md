# Two remaining schedules with unequal error capacities

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Common history and fixed presentation order as in critical131, analogous to [adaptive covering](https://arxiv.org/abs/0909.0029) with separately capped directional errors. Let the two live policies have remaining capacities (a,b),(c,d), where each coordinate is decremented only on one type of mistaken prediction. Death occurs at −1. The horizon is the number of future steps for which some policy can always remain live. Policy identities and state can be tracked deterministically from the common outcomes.

## Correction

The predicted maximum of the single policy and persistent opposite-action bounds is false. Already (0,0),(1,1) gives three versus two. At (r,r),(2r+1,2r+1) the true value is 5r+3 against 4r+2 predicted, an unbounded gap. Sol independently found the exact formula. Its example with (n,n),(1,1) gives a constant gap of two for n≥3. Its use of max(2n,n+3) for that example needs the persistent term n+4. The proofs here do not rely on that example.

Write S=a+b+c+d, q=max(min(a,c),min(b,d)). The exact horizon is

    T = S+1−q.

For the lower bound always predict oppositely, so one counter is debited per step. Avoid exposing any zero counter whose owner's other counter exceeds the initial q. This is possible because such an owner must expose the other, large coordinate. Both policies cannot demand exposure of the same type, since one counter of each type was initially at most q and capacities only decrease. Upon a death at step t, counting the final decrement to −1, the survivor has at least S−t+1−q total capacity. A lone policy can protect that many steps by exposing only a positive counter. This proves the lower bound even if death is delayed past the horizon.

For the upper bound an adversary decreases the stated potential by at least one. On agreement attack both. S drops by two and q by at most one if both stay live. With opposite predictions attack the coordinate of a type whose minimum is not uniquely largest, so q stays fixed. If a policy dies the attacked counter was zero and its other counter at least q, leaving the survivor with total at most S−q. A lone policy can always be made wrong. The value of an empty family is −1. This proves the claim and specializes to 3m+1 for equal budgets.

## Independent finite recurrence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py then second.py. For every split maximize one plus the minimum horizon among changing successors. A self-loop on unanimous correct feedback can be ignored, since spending a step without damage cannot help the adversary and one can repeat the same split. Symmetry sorts policies and swaps both coordinates globally. The persistent prediction failed for 5551 of 19,306 unordered pairs with coordinates from 0 through 13. The new value matched all. First pass 56,042 states and 408,484 splits including three-policy checks. Second 14,148 states and 73,332 splits. For three identical policies at m=0 through 8 the exact horizons were 1,5,9,12,16,19,23,26,30. For positive m this suggests floor(7m/2)+2. A finite table cannot settle the limit. Next derive a three-policy bound by tracking what the first death leaves for the pair.
Evidence manifest SHA-256 e7bab96fd7575d65f0153d1a9cfe7adf460fce16c92342a20a6843262848e625.
