Sat Dec 19 15:33:43 UTC 2026
# Two Jensen steps
h(exp(t)) is convex, so h(xy)≤(h(x²)+h(y²))/2. G convex on positive reals, so [G(2x)+G(2y)]/2≥G(x+y). Recurrence yields the inequality. Use x,y effective sizes in the actual model and z=x+y−pxy exp(d). G(z)−G(x+y)=0 for z≥√λ. For z below that and x,y≥1, Lipschitz constant finite and sum of xy(exp(d)−1) bounded by actual scaled losses. Thus correction O(p) per leaf on competitive sequences. For unused checks m<n note mT−C≥ns−(n−m)T. Compute savings s(λ)=Σ 2^(−j−1)[ln(λ/4^j)]_+. Test dual and scalar prediction.
