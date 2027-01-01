2026-12-19T17:27:02Z
# Independent challenge to the pair formula

For live capacities `(a,b),(c,d)`, the exact guaranteed horizon is
`a+b+c+d+1−max(min(a,c),min(b,d))`.
A capacity counts additional mistakes the policy can sustain. A mistake against a zero capacity kills that policy on that outcome.

The smallest counterexample by total capacity is `(1,1),(0,0)`. The registered formula gives 2 and the exact horizon is 3. For total capacity 0 or 1, one of `max(a,d),max(b,c)` is zero and the registered formula equals the exact horizon.

## Lower bound

Put `S=a+b+c+d` and `k=max(min(a,c),min(b,d))`. Make opposite predictions while both policies are alive. This exposes either the pair `a,d` or the pair `b,c` to mistakes. Every outcome before the first death consumes one unit of total capacity. On the first death, let `w` be the remaining capacity of the dead policy in the coordinate that did not cause its death. At that point, protecting the survivor gives a total horizon of at least `S+1−w`. The death outcome is itself covered by the survivor.

At least one of `a,c` and at least one of `b,d` are at most `k`. If `a,d` are both at most `k`, expose `b,c` until the first death. If `b,c` are both at most `k`, expose `a,d`. In either case `w≤k`. Otherwise one policy has both capacities at most `k`. Choose an orientation that exposes a chosen coordinate of the other policy. Keep it until that coordinate becomes at most `k` or the first policy dies. The first policy dies with `w≤k`. If the coordinate becomes at most `k`, switch orientation. The newly exposed coordinate of the other policy now also has an unexposed partner at most `k`, so either death is safe. This phase terminates because each outcome either consumes one of the exposed capacities or kills a policy.

## Upper bound

With two live policies assign potential `S+1−k`. A singleton has potential equal to its two capacities summed, since an adversary can force a mistake at every step. While two policies are live, an adversary can decrease potential by at least one on each outcome that leaves a survivor.

If predictions agree, choose the outcome that attacks both on the same type of truth. When both live through the outcome, `S` falls by two and `k` falls by at most one. For opposite predictions, the exposed pair contains one coordinate of each truth type. Choose an exposed coordinate belonging to a minimum that is not uniquely largest in the expression for `k`. If the policy lives through the attack, `k` stays fixed and `S` falls by one.

For either action, if the chosen outcome kills a policy, its attacked coordinate was zero. The minimum for that truth type was therefore zero and its other capacity was at least `k`. The survivor's capacity sum is at most `S−k`, even before accounting for a possible simultaneous mistake against it. If both policies die the outcome is immediately uncovered. This yields the upper bound by induction, including the singleton case.

The registered persistent strategies remain lower bounds. Switching is essential in the counterexample and can also yield a gap of order the total budget. For example, `(n,n),(0,0)` with `n≥1` gives `2n+1`, while the registered formula gives `2n`. More generally `(n,n),(1,1)` gives `2n+2`, while the registered formula gives `max(2n,n+3)`.

Scope is the pair claim only. Evidence is a paper proof. No computation, builds or external services used. Inference cost unknown.
