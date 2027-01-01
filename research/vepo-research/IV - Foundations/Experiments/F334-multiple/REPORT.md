# With uniform smaller tables, omit from the missing views

Saved d4a703757f3aac59aebddf74e71a62ffeb5b401cce518184cb838af18731d756, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 92564ff6d8f6c2cf7a87110b294a2566ad540f4237027d983e9099830d51d484. Compare [limited independence](https://www.math.tau.ac.il/~peledron/homepage_files/K-wise_extended_abstract_2.pdf) and [randomized regret](https://arxiv.org/abs/1401.7043). Here optimize adaptive threshold verification under specified missing views of an otherwise uniform population.

Accept above r successes in n≥2 binary checks, 0≤r<n, inspect n−1. Know all (n−2)-tables and n−k maximal proper tables, all uniform, 1≤k≤n. Let K be the k indices for which the table deleting that index is missing. Let p=C(n−1,r)/2^(n−1). The exact minimax excess probability of an unresolved result over the optimum knowing the workload law is

    p max(1/2,1−1/k)

except for n=k=2 and n=k=3,r=1, where the factor doubles. For k≥2 omit a uniformly selected index in K. At k=1 mix that omission equally with any one other. These are randomized fixed plans. Adaptivity cannot lower the value.

## Proof

On sign inputs z_i=(−1)^x_i, write h=∏z_i. Known moments force the density relative to uniform to be 1+h(b+Σ a_i z_i) with a supported on K. Every adaptive tree leaves exactly C(n−1,r) unresolved edges by independence under uniform inspection. Each has lower rank r. Its endpoint probability is 2^(1−n)(1+s a_i) for omitted index i, s=(−1)^r. Thus the vector of counts by omission, divided by the common number of edges, reduces every policy to a mixture of fixed omissions simultaneously under every law. The oracle picks min_i s a_i.

When k<n a spare sign gives both full parities for each configuration on K, so feasible a form the unit one-norm ball there. Against adverse a=−s e_j every planner with omission weights w incurs normalized regret 1−w_j. For k=1 the opposite sign also forces w_j. Equal mass on K when k≥2, or equal split with a spare when k=1, attains the claimed value against every signed axis, hence the ball by convexity. In particular at k≥2, putting any mass outside K strictly worsens the bound.

At k=n Sol missing334 gave this finite reduction. For even n, nonnegativity permits a b precisely when max over odd-parity z of a·z minus min over even-parity z of a·z is at most two. The extremal signs for unrestricted max and min have the same parity, so exactly one may need a least-magnitude flip. Equivalently Σ|a_i|−min|a_i|≤1. Subtract the minimum magnitude m in each coordinate towards zero. The residual has total magnitude at most 1−(n−1)m. Thus it suffices to test signed axes and all sign vectors scaled by 1/(n−1). For odd n, z and −z give the same hz and opposite h, so b=0 is feasible whenever any b is. The maximum a·z over negative parity vectors must be at most one. When the sign pattern of a has negative product this gives the one-norm ball. Otherwise Σ|a_i|−2m≤1, yielding signed axes and positive-product signs scaled by 1/(n−2). Zeros cause no ambiguity in these bounds.

Uniform mixing is minimax here by permutation symmetry and convexity. On the extra vectors its largest possible normalized regret is at most 2(n−1) divided by n times the respective scale denominator. This is at most 1−1/n unless n=2 or 3. In two bits opposite signs attain one. For n=3 positive-product vectors have either all positive entries or two negative entries. When r=1 they attain 4/3 by a=(1,−1,−1), and when r is even at most 2/3. Continuity permits taking suprema with full support.

## Computation

Python3.13 -B offline.py reproduces first.txt. For all 139 triples through n=7, the maximum over candidate vectors matches a scalar decision-tree lower bound from an adversarial prior. Compare average oracle cost with optimal cost on the averaged law, using symmetry of the adverse index in K, both signs when k=1, and the two exceptional orbits. 568228 units with one replay reserved inside 1800000. Inference unknown. Next remove the smaller table guarantee. For multiple missing views, the marginal identities themselves may matter.
