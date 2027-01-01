# Local proof checking and reconstruction without a flow solver

All eleven lexicographic optima of total136 were checked by a second path. Starting from the peak certificate, derive forced masks with the saved order_space implementation, then verify all candidate lower bounds and a single attaining witness. This checker accepts a superset of possible boundary masks for computing lower bounds, so any spurious mask can weaken the proof but cannot incorrectly raise it. The checker uses only subset tables for candidate segments, with no call to the solver for minimum cuts.

## Local conditions imply global optimality

For each ordered block B_i let P_i be the union through i. Compute the average increment a_i across the block and require these slopes to be nondecreasing. For every T contained in B_i require

    r_i(T) = g(P_{i−1} union T) − g(P_{i−1}) − a_i |T| ≥ 0.

Residuals vanish at the empty and full block. Sol cert137 supplied the direct proof. By submodularity and telescoping, g(S) ≥ g(empty) plus the sum of a_i |S intersect B_i| and r_i(S intersect B_i), with equality for every block-respecting prefix. Grouping any order stably by block minimizes the modular term at each size. Each within-block prefix occurs at least once in the original, so grouping counts its nonnegative residual once and can only decrease the total. This is a local certificate in the spirit of [base polyhedra](https://www.jstage.jst.go.jp/article/jorsj/27/2/27_KJ00001202429/_pdf) and [submodular scheduling](https://arxiv.org/abs/1607.07598). Peak preservation is separate. Sol gave grouped costs 1,11,5 and interleaved 10,4,5, where a cap of 10 forbids both grouped orders.

Local tables also prove the shifted exchange guard by checking the linear inequality at knots, since interpolation bounds every size. Strip constant full-domain contributions before the block test, adding them back to totals. Index tables by normalized local masks and weights. The original flow-based partitions all passed. On 021 the checker consumed 1747 block entries, 67 distinct local tables and 18232 table states, compared with 578048 uncached local states in total136. Five malformed block fixtures were rejected.

## Avoiding stored partitions

A global optimum projected into all side domains and split by its lower convex hull failed the local subset inequalities on all eleven cases. The straightforward orientation guess can also fail on optionals at the ends. Instead move a violating subset to the front of its block. Old block endpoints persist, so the new lower hull is weakly below the old one everywhere and strictly lower at the violation. Iterate, with practical limits on width, work and rounds. This succeeded on ten pairs, capping at width 18 on 240. Reverse greedy without order hints by itself hit four width guards. Searching for a cheaper subset by local descent from both ends on wide blocks before exact table lookup then succeeded on all eleven. Descent alone cannot certify absence of a violation. The complete exact tests remain. On 021 the latter setting used 5208 total table states, 43298 charged updates, 20764794 charged projections including search work, and peak probe width ten. This checks the totals with independently generated partitions. Recovery of the final witness still uses total136 in this study.

Private cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d, same controls as total136. CPython 3.13.12 from Slot bash "$E/replay.sh" for cert137. Stages exercised separately and wrapper syntax checked. Evidence f6185ba3900c2d24b2d62fb03182686da0ce0c8a7fc872d623990babb831696d. No timing claim. Next synthesize the witness directly while generating the proof and integrate a checked CLI.
