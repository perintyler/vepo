# Leave out checks with a calibrated fallback

For a known list of conflicts, bit i means that proposal i is active. A conflict occurs when all bits of any edge mask are active. Given proposed orders in which to defer checks, find the longest initial segment whose estimated ambiguity passes an exact binomial test. On a new run the remaining checks either prove the answer or signal the need for more checks.

Run with research/foundations on the Python import path.

```python
from fractions import Fraction
from omissions import calibrate, pilot_order, resolve

# Proposals 0 and 1 together conflict, as do proposals 1 and 2.
edges = (0b011, 0b110)
order = pilot_order(3, 0b111, (2, 0, 1))
rows = (0b000,) * 97 + (0b010,) * 3
result = calibrate(3, edges, (order,), rows, risk=Fraction(1, 10))
assert result.omitted == 0b101 and result.required == 0b010
assert result.cutoff == 4 and result.ambiguous_rows == 3
assert resolve(3, edges, result.omitted, 0b000) is False
assert resolve(3, edges, result.omitted, 0b010) is None
```

The example uses synthetic data to demonstrate the arithmetic. For a statistical guarantee fix the rule, orders, risk threshold, sample size and confidence level before seeing validation outcomes. Keep the complete validation rows independent of pilot data. They must be iid draws from the same population as the next run. Dependence within each row is allowed. Reusing the validation rows to revise the orders, threshold or conflict rule can invalidate the guarantee.

* Provide a tuple of omission sequences, each represented by a tuple of distinct indices with the first index deferred first. They need not cover all inputs. An optional pilot helper filters a supplied full permutation to active checks. Random permutations on independent pilot rows are useful when many checks are active.
* The planner returns the longest passing length in each order, the winning order index (earliest tie), and complementary omission and required masks. A cutoff of −1 means the validation set cannot certify even zero observed ambiguities. In that case defer no checks except for structurally constant rules.
* Supply the active bits among the required checks to `resolve`. All required bits are assumed observed. Test explicitly for `None`. If undecided, obtain more outcomes before acting. No checks are executed by this module.

With confidence at least 1−delta (95% by default), the probability of an undecided answer on a new run is at most `risk`. Ambiguity means that setting all deferred bits off versus on gives different conflict decisions. It can only increase as the omitted prefix grows. For L orders the inclusive cutoff is the largest count whose lower binomial tail at the risk threshold is at most delta/L. If a prefix with true ambiguity above the threshold passes, the first such unsafe prefix in its order must also pass. This event has probability at most delta/L per order, with no independence needed between orders.

Each row contributes just its first ambiguous prefix length. On a conflicting row every active edge must lose a member. On a conflict-free row some edge must have all its missing members deferred. This takes a single pass over edge memberships per row per order. The planner searches only the supplied orders and gives no guarantee of the optimal number of deferrals.

Limits are 4096 inputs, 16384 edges, 64 orders, 4096 validation rows, four million scanned edge memberships across rows and orders, and exact Fraction thresholds strictly between zero and one with denominators at most 65535. Use tuples for collections and integer masks for edges and rows. An empty family is always clear and an empty edge always conflicts.
