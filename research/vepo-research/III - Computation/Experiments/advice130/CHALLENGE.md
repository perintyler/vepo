2026-12-19T17:17:51Z

# Independent challenge to the adaptive volume prediction

The adaptive and nonadaptive maximum volumes agree **exactly** on every fixed-weight type. The limiting worst-type rate is positive precisely when the square roots of the two normalized budgets sum to less than one.

## Exact type count

Write (m) for the number of unresolved paths, (h) for the number of healthy paths among them, and (b,k) for the remaining bulk and scout error budgets. A negative budget forbids all completions. For nonnegative budgets put
[
t=min(m,max(0,h+b-k)).
]
Any fixed bulk set of size (t) achieves the optimal adaptive success count
[
V(m,h,b,k)=sum_{jge max(h-k,t-b)}
  {tchoose j}{m-tchoose h-j},
]
with binomial coefficients zero for out-of-range lower arguments. Here (j) is the number of healthy paths in the bulk set.

Prove optimality by induction on (m). If (kge h), then (tle b) and every type member succeeds with the displayed bulk set. If (bge m-h), then (m-tle k) and again every type member succeeds. These cases include (m=0). In the remaining case (k<h<m-b), the target (t=h+b-k) is in ([1,m-1]). Any first path can be chosen because the type is symmetric. If the initial action is bulk, its healthy and failed branches reduce to ((h-1,b,k)) and ((h,b-1,k)) on (m-1) paths. Both live branches have target bulk size (t-1). If the action is scout, the corresponding states are ((h-1,b,k-1)) and ((h,b,k)). Both live branches have target bulk size (t). For either action, fix the same remaining bulk set of the appropriate size across both branches. By induction it attains each branch's maximum, including zero on any forbidden branch. The resulting total is the displayed count. The reduction counts arbitrary first-resolution order. Payloads can be fixed as a table of possible answers in each status, so for a deterministic policy they give no additional branching on the completion once a path and its status are fixed.

For (N_h={pchoose h}) and (V_h=V(p,h,b,k)), at least (max_h N_h/V_h) policies are necessary. For each type, a uniformly permuted optimal bulk set covers any given member with probability (V_h/N_h). Taking (lceil (N_h/V_h)(1+ln N_h)ceil) independent permutations leaves expected uncovered count below one, hence a cover exists. The union over all types gives a polynomial-factor upper bound. This proves an additive (O(log p)) error in the minimum log policy count.

## Limiting exponent

Let (b/p	oeta) and (k/p	okappa), with both fractions nonnegative. If (eta+kappage1), the limiting rate is zero. For (eta+kappa<1), types covered entirely have zero exponent. On the interior put (x=h/p) in the limit and define
[
a=x-kappa,qquad c=1-x-eta,qquad t_*=a+eta.
]
The volume is the upper tail of the healthy intersection with the bulk set, whose lower endpoint is (a). The binomial entropy bounds, together with at most (p+1) summands, give the gap by maximizing the joint entropy over intersection fractions at least (a). The unconstrained maximizer is (x t_*), and (a-x t_*=ac-etakappa). Thus the gap is zero for (acleetakappa). In the positive region the maximum admissible entropy is at intersection (a), and the gap in bits per path is
[
G(x)=H_2(t_*)-xH_2(kappa/x)-(1-x)H_2(eta/(1-x)).
]
These entropy approximations have a uniform (O(log p/p)) error using the actual normalized budgets. One can take the continuum maximum by continuity of the entropy on the probability simplex and the density of the type grid. For a sum of limiting budgets equal to one, the interior shrinks to a point and the same continuity yields zero.

Where the gap is positive, the sign of its derivative is the sign of
[
(c+kappa)a(c+eta)-(a+eta)(a+kappa)c
=(c-a)(ac-etakappa).
]
Consequently the maximum occurs at (a=c=(1-eta-kappa)/2). This region exists exactly when (sqrt{eta}+sqrt{kappa}<1). In that case set (x_*=(1+kappa-eta)/2). The limiting rate is
[
H_2(x_*)-x_*H_2(kappa/x_*)-(1-x_*)H_2(eta/(1-x_*)).
]
The conventions (H_2(0)=H_2(1)=0) cover zero budgets. On the threshold the normalized rate vanishes. The result does not imply a bounded number of policies there.

Independent algebraic proof, with no computational tests. Inference cost unknown.
