# The worker capacity region under limited communication

Saved e08e828670dce2caf41ca603853721bf2383dea2568079f44330dce30148250a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 44a1288992379937f8435e2f1673354e2366411cc13ef11b3427abb34e38237e. Take n independent identical finite local decision problems with R fixed synchronous rounds. Every local batch is selected from a finite set using past rounds. Within a round observations become available only after all selections. Local actions have bounded nonnegative integer costs. Any local problem permits a zero-cost strategy with positive success. Resource in round r is floor(n c_r) for fixed c_r>0. All copies must succeed.

For a local policy with random round costs X and success indicator Y let f(λ) maximize E[Y exp(−λ·X)] over local policies. Then optimal joint log success equals

    n min_(λ≥0) [λ·c + log f(λ)] + O(log(n+1)).

The zero-exponent region is exactly the upward closure of the convex hull of mean cost vectors of single-copy policies with certain success. Strict slack in all coordinates gives success tending to one. Thus arbitrary cross-copy feedback cannot improve the critical resource surface. This is a distribution-specific extension of F372, related to [direct product potentials](https://arxiv.org/pdf/1005.0644) and [limited adaptivity](https://proceedings.mlr.press/v65/agarwal17c.html).

## Proof

Price round-r actions by the rth multiplier. Conditional on global history the local uncertainties remain independent, so the discounted conditional Bellman product contracts in expectation round by round, exactly as in F372. This gives the upper bound. Strict positivity of budgets and the costless option give coercivity. At a minimizer, the subgradient condition for the maximum of finitely many log transforms gives a convex combination of active tilted mean costs ≤c, with equality in positive-price dimensions. At most R+1 policies suffice by convex dependence elimination. Use that mixture independently on each copy. All active discounted values agree, so tilting leaves the mixing proportions unchanged.

Under the tilted successful law round each joint policy and cost type count down from its expected count. The counts sum to n minus a bounded integer h. Assign the leftover h copies to the costless strategy. The n−h copies retain their rounded counts, each within bounded distance of the corresponding expectation at n−h. Their probability is inverse polynomial or larger by the multinomial formula. All used resources are integers bounded by nc since costs are nonnegative. Undoing the tilt recovers the exponent up to O(log n), with only constant loss for the h guesses. Stop if capacity would be exceeded. No counted event is lost. Sol facet373 independently gave the slack argument.

The value at λ=0 is zero iff some policy is certain. Then the same directional optimality condition at zero gives the stated region since only certain policies are active there. With strict slack, independent allocations by those policies overflow with exponentially small probability. At a boundary this need not hold. Sol's example reveals an independent fair-or-biased random demand with probability p in (0,1) at unit cost in the first round. In round two a demanded copy needs one probe or guesses a fair bit independently. With capacities (1,p), the best joint success tends to one half by binomial concentration in the central window. Conditional failure risk is governed by 2 to the negative excess demand. All demands are seen before the second round.

## Uniform lists and two rounds

For m equally likely candidates let x be first-round probes on a single list, 0≤x≤m−1. Certain recovery requires, after no hit, m−1−x further probes. Thus the lower boundary is the linear interpolation of

    g(x)=(m−x)(m−1−x)/m.

The points form a convex sequence. At equal capacity the threshold is the crossing g(c)=c on that interpolation. For m=4 the threshold is 5/4, achieved by mixing first-round counts one and two in proportions 3/4 and 1/4, versus 3/2 with the best fixed identical count. For large m the normalized threshold tends to (3−√5)/2.

Python3.13.12 -B offline.py reproduces first.txt. Exact crossing against all two-policy mixtures for m=3..7. Exhaustive first allocation by symmetry and second-round optimization for n=2..4 at all integer capacities checked three positive price pairs in each setting. 487744 units including replay. Inference unknown. Next resolve the critical scaling window on this curved boundary.
