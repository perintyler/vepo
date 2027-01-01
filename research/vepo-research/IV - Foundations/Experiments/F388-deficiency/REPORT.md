# A sharp square-root loss for combining local decisions

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 596b75084c3f04f73a755ab145f52940ff2358562556e28a898941afcf3a4b03. Compare two three-regime channels with at most three outcomes each. Assume every entry ≥η>0. Distance means the supremum of absolute differences of optimal Bayes rewards over all priors and finite menus with payoffs in [0,1]. This is a decision comparison in the sense of [statistical deficiency](https://www.cambridge.org/core/books/abs/comparison-of-statistical-experiments/deficiencies/AABD0ACA1EC297492575D9144B71AE7E). If each pair restriction has distance ≤ε, the full distance is O_η(√ε), and the power cannot improve. Four outcomes per channel can already break exact identifiability by F383.

## Lower example

Use a=1+t with 0<t≤1 and Z=a+1+1/a. Both baseline rows are uniform. Other rows in A are (a,1,1/a) and (1,a,1/a) divided by Z. B interchanges a and 1/a throughout these rows. The two baseline comparisons match by permutation. Uniform three-way classification gives A an advantage (a/Z−1/3)/3, linear to first order.

For the remaining pair let F(x,y) be maximum expected reward on one unnormalized column, incorporating the chosen prior. Write b=F(1,1). After aligning proportional outcomes, the difference is

    t [F(a,1)+F(1,a)−(a+1)b] / (aZ).

The bracket is nonnegative by subadditivity. It is ≤tb by monotonicity and homogeneity, and ≤t(1−b) by bounding each increment using its prior weight. Uniform pair classification attains t/2 in the bracket. Thus pair distance is exactly t²/(2aZ). Sol mod388 independently confirmed the orders.

## Upper bound

Use signed baseline masses μ at log ratios (x,y) as in F385, with up to six points. All coordinates and likelihood magnitudes lie in compact ranges depending on η. Each decision value difference is the signed sum of a uniformly bounded Lipschitz function of (x,y), since it is a maximum of linear forms in (1,exp x,exp y) with bounded coefficients.

For a pair use the baseline mass on its log ratio u (for the nonbaseline pair these are μ exp x on y−x). A binary menu at equal prior can compare exp u to any fixed threshold in the compact range by normalizing both payoffs. Thus the signed sum of (exp u−b)_+ is O_η(ε) for every such threshold b. Across a gap of width greater than s in log ratios the difference quotient on the empty interval in likelihood space bounds cumulative signed mass on either side by O_η(ε/s). Total mass is zero. Hence each cluster split at gaps greater than s has that bound.

Take s=√ε for ε>0. Snap the finitely many points by O(s) to make all within-cluster equalities exact simultaneously for x,y,y−x. Indeed these are homogeneous linear equations in at most twelve unknowns, with residuals ≤5s and finitely many possible coefficient matrices. Projection onto the kernel changes the coordinates by at most a fixed multiple of the residual norm on the orthogonal complement. Coincidences can merge clusters. Aggregate masses at coincident points. All line sums along the two axes and weighted diagonal now have magnitude O_η(s), including the error in exp x and any merging. Decision differences change by at most O_η(s).

Whenever a point has no companion in one direction, remove it. Its mass is O_η(s), and only a bounded number of removals is needed. Any remaining support with companions everywhere must have at least six vertices by the F385 chamber count, which needs only the companion property. Thus it has exactly six, all vertices. All relevant lines are pairs. The coordinate pairs form one connected graph since every component has at least four vertices. Absolute masses therefore agree up to O_η(s). For each diagonal pair, weighted cancellation forces either both masses small or opposite signs. Their ordinary sum is O_η(s), and either mass times the distance between points is O_η(s) by subtracting the ordinary and weighted equations and using the bounded inverse derivative of exp. Every such pair contributes O_η(s) against any bounded Lipschitz test. This proves the claim, with the exact zero case covered by F385 or by taking limits.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exact menu checks for six scales, priors in sixths and one to three actions with payoffs in half units on the nontrivial pair. All attained the formula. Uniform classification checked jointly. 21672 units including replay. Inference unknown. Next investigate whether cancellation at first order has a parity restriction on larger panels.
