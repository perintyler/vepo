# Independent challenge to homogeneous121

UTC 2026-12-19T16:46:45Z (start of derivation). Cost: paper derivation only. Inference cost unknown.

For a fixed active count (A>0), the matching certificate is (n+p-min(A,p)). For (A=0) it is (n). Every row costs one first submission. Let (e) count subsequent submissions. On each instance the excess is (e-[p-min(A,p)]) if (A>0), and (e) otherwise.

## Exact finite bound

Use state `(u,q,a,b)`, with (u) untested rows, (q) missing classes, (a) active rows seen capped at (p), and (b) calls left. Let (V(u,q,a,b)) be the minimum worst-case value of **additional** repeat submissions minus the final certificate's repeat count. The answer is (V(n,p,0,p+k)). A repeat incurred earlier adds a fixed constant to the continuation value and need not enter the state.

If (u=0) and (a=0), the value is zero. If (u=0) and (a>0), the value is (q-p+a) when (b ≥ q), and (∞) otherwise. If (u>0) and (b=0), the value is (∞). For all other states take the minimum over the following transitions. For a batch of (x) untested rows take the maximum over (0 ≤ t ≤ x), the possible active count in that batch. Write (a'=min(p,a+t)). Every transition consumes one call.

| Available action | Next (u,q,a) | Repeat cost |
|---|---|---|
| (q>0), submit (1 ≤ x ≤ u) fresh rows on a missing path | (u-x,q-[t > 0],a') | 0 |
| (a>0, q>0), submit one known active row and (0 ≤ x ≤ u) fresh rows on a missing path | (u-x,q-1,a') | 1 |
| (q<p), submit (1 ≤ x ≤ u) fresh rows on an acquired path | (u-x,q,a') | 0 |

If the action set is empty, the value is (∞). This is an equality, giving both a feasible policy and a lower bound. For the upper bound implement each minimizing action with any eligible path and rows. For the lower bound fix arbitrary payload answers consistent with the chosen gates. Every untested gate is still independently unconstrained, so every count in the maximizing branch is realized by a fixed instance for the deterministic policy. The identities and payload bytes do not change the available continuation types. Remove previously tested inactive rows, duplicate known-active witnesses and known-active witnesses on already acquired paths. Calls made empty by removal supply no new information and may be skipped. The remaining actions are exactly those listed. A call that tests fresh rows cannot reveal more than one class. The acquired-path action can also be omitted when (q>0): move its fresh batch to a missing path, ignore any extra class learned when simulating the original continuation, and retain the same budget and repeat count.

The recurrence has (O((n+1)(p+1)^2(p+k+1))) states and (O(n^2)) transition work per state. It applies to deterministic policies and to a pathwise bound required for every realization of a randomized policy's coins.

## Mixed probes and endpoint checks

The mixed branch is essential in reachable continuation states. With (n=p=3, k=1), suppose the first two calls test one fresh row each, learn one active row and then one inactive row, and acquire one class. There are two calls, two missing classes and one fresh row left. Put the fresh row alongside a known-active witness on one missing path and complete the other path. Excess is one if the fresh row is active and zero otherwise. Without mixing, each remaining call must acquire one of the two missing classes even when the fresh row is inactive, so there is no feasible continuation. This is a strict continuation separation. Whether forbidding mixed calls changes the best value at an initial state is a separate question.

With (k=0) the first call must test all rows. Any omitted row could be the sole active row, leaving all (p) classes with (p-1) calls. The sharp worst-case excess is therefore (min(n,p)-1) for positive (n,p).

For (p ≥ 2), zero worst-case excess holds exactly when (k ≥ n-1). Along the all-inactive prefix every query must test at most one fresh row. Two active rows in a single fresh batch with all other rows inactive would acquire at most one class on their first submissions, against a matching of size two. A sole active row tested last forces at least (n-1) preceding calls and (p) calls from its discovery onward. Conversely test fresh rows singly, using an unacquired path until all rows are tested or all (p) classes are acquired. In the latter case batch any remaining rows in one call, using an acquired path. In the former case, with at least one active row, finish every missing class on a known active row. This uses at most (n+p-1) calls and attains the certificate throughout. For (p=1), one all-row call always attains the certificate.
