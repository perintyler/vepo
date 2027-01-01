# Paper challenge to the AC + BD first action at cap four

2026-12-19T19:46:45Z. Paper only. Inference cost unknown.

The proposed first (x) action on one (AC) and one (BD) in each group cannot give strict savings. This obstruction concerns that specific first action. It leaves other fixed-optimal first actions open.

Write the untouched square as (a=AC,b=AD,c=BC,d=BD). Charge repeats only. Conditional on one original live row, say (AC), the fixed (yyx) continuation costs (3/4) in expectation. Test (a,b) at the first (y), buy (C) at the second (y) through a known-live representative if (a) died, and let all still-untouched (C) rows go to the last (x). When (b) dies, test (d) on the second (y) to finish (D). The (C) purchase costs (1/2) in expectation and the (B) purchase costs (1/4). The tempting strictly improving (yxy) continuation also costs (3/4). Charging (yyx) a (B) repeat whenever (a) died and (c) lives overcounts because the mandatory (C) purchase permits postponing (c).

In the one-live case an (x)-first suffix leaves too few (y) slots to avoid buying the original known-live (C): with just one (y), buying is mandatory even when simultaneous fresh tests could supply (C). A suffix without (x) cannot certify (B). After a first (y), both (xy) and (yx) have the same conditional cost. A still-missing known-active (C) is mandatory either way. If a known-live (B) exists, both orders must buy (B), and no fresh row needs to cause any further repeat. If no known-live (B) exists, only (D) can be both missing and not known active. In that case the untouched (BD) row, if present and live, causes a (D) repeat in (xy) or a (B) repeat in (yx). The other orders either lose a necessary path or have no advantage when that path is unnecessary. Minimizing over the first (y) subset thus reduces to (yyx); including all fresh (A) rows is harmless, and including neither, only (c), only (d), or both gives (3/4,7/8,1,1), respectively.

With both original rows live, both (x) classes are already covered. Each of the two known-active (y) classes has probability (1/4) of having no live untouched representative, forcing its repeat. Testing all four at the first (y) and buying the missing classes at the second (y) attains (1/2).

With both original rows dead, the untouched square is symmetric in the two paths. Suppose the next call is (x), and classify its fresh subset by the square symmetries. The minimum expected three-call repeats are bounded below as follows, permitting the final order to depend on the outcome.

| First subset | Bound |
|---|---:|
| Empty | (3/2) |
| Singleton | (11/8) |
| Two sharing the (x) class | (23/16) |
| Two sharing the (y) class | (19/16) |
| Two with disjoint endpoints | (5/4) |
| Three | (5/4) |
| Four | (3/2) |

For the two final calls in either order, the first path must buy each missing known-active class and test all untouched rows whose class is still neither covered nor known active. The other fresh rows can wait, reducing the set of obligations that can require repeats on the last path. This yields the first five rows by the uniform outcomes on at most two tested rows, taking the cheaper order after observing the outcome. Repeating a symbol in both final calls can only apply when the omitted path has no outstanding obligations, and in this square after a single (x) call that requires every row to have been tested dead. For three and four tested rows, the expected count of known-active (y) classes already gives the displayed lower bounds since each requires its own repeat at the sole (y) if the order ends in (xy). For the three-row case with order (yy), the only untested row must have an already covered (x) class, and two (y) calls might avoid an otherwise necessary repeat. This case requires a separate check described below.

For three tested rows (a,b,c), (d) is the only untouched row. If (c) is dead, (x) is mandatory and the two-order lower bound is at least the number of observed active (y) classes. If (c) is live, a two-(y) suffix can sometimes save the repeat for (D) using fresh (d). Specifically (C) then always needs one repeat, and if (b) is live (D) needs at least (1/2) in expectation; if (b) is dead no (D) repeat is required. When (c) is dead the cheaper-order costs for (a,b=(0,0),(1,0),(0,1),(1,1)) are (1/2,3/2,1,2). When (c) is live the lower bounds for the same four states are (1,1,3/2,3/2). The average is (5/4). With all four tested, each known-live (y) class costs its repeat because no fresh candidates remain. The bound (19/16) is attained by a fixed (xxy) suffix, taking its first two rows to share the (y) class. Exchange (x) and (y) to use (yyx).

Thus the four conditional single-group minima average to (51/64) repeats per group, matching the fixed optimum. Other groups' observations provide no information about the focal group's unobserved gates, so projecting a joint continuation onto each group cannot beat these minima. Any positive multigroup witness must use a different initial action in at least one group.

## Correction

2026-12-19T19:47:56Z. The obstruction above is false. In the dead/dead residual square, take the first (y) on diagonally opposite (a,d). When both live, all (y) classes are already covered, so the final two symbols can both be (x) even though there are live rows. Test (b,c) on the first (x) and buy each still-missing (x) class on the last (x). This costs one in expectation instead of the two mandatory purchases in (yx). Every other outcome costs one in (yx), so the diagonal adaptive continuation costs one overall against the fixed (19/16). The diagonal action pays an upfront (1/16) expected gap when constrained to (yx).

For the natural both-original-live filler, test all four fresh rows in the first (y). Baseline expected cost is (1/2) and final (xx) is available exactly when both (y) classes were supplied, with probability (9/16). Choosing the focal diagonal action and switching only when all fillers are ready saves ((9/16)^{M-1}/4-1/16) conditional on the initial exceptional branch. This is positive for one through three groups and negative from four onward. Forcing readiness on every outcome instead mandates two precautionary purchases in that first (y), exceeding the filler baseline. These calculations concern the specified focal and filler policy.
