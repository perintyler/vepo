# Uniform pricing from stopped totals has a logarithmic bottleneck

Saved e314685c2c9f8593a6ed93350efe778a7121421b828cdf80458c1f3bf072b640, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 199dd88d3f07a66f4cb2d4204f97fa2b9fab28c3bd02e2f983e994b276227f79. In F491 suppose N independent panels use the same known deterministic policy reaching maximum length h. Over all such policies and all latent laws, estimating error of a hypothetical odd H-vote majority with expected absolute error ≤.03 has horizons up to constants

    k⁴ with labels,   k² without,   k=min(h,ln N),

as N,h grow. Compare F489's h k³ and h k for complete panels. This is a worst-case statement. Policy geometry can make a difference even at the same maximal number of observations. The argument combines [binomial sequential sufficiency](https://www.mathnet.ru/links/f4693468c26e5d01ff6fcc74846e40cf/tvp2849.pdf) and bounded-degree approximation in [binomial mixtures](https://proceedings.mlr.press/v97/vinayak19a/vinayak19a.pdf).

## Upper

Choose one deepest ordered path with signs s₁,…,s_h. For fixed truth let z be the mean raw sign. Under a fixed accuracy z is either x or −x. Put P₀=1 and P_j=∏_{i≤j}(1+s_i z)/2. By F491 every P_j has an unbiased estimator in [0,1] given the stopped totals, namely the fraction of compatible terminal paths starting with that prefix. No assumption of a positive lower bound on any path probability is needed.

The triangular basis inversion need only be exponential. Multiplication by z acts as

    z P_j = s_{j+1} (2 P_{j+1} − P_j).

Thus the sum of absolute coefficients for z^d is at most 3^d. Sol inversion492 independently obtained an exponential bound by Newton interpolation. Use F488 to approximate the target to .01 with d=floor(c k), at the indicated horizons for sufficiently small horizon constants. Monomial coefficient sum is exp(O(d)) as in F489. With labels retain just truth yes and multiply by two so z=x in the retained estimates. Without labels use the even approximant. The resulting single-task statistic has magnitude exp(O(d)) uniformly over all rules. Small enough c makes its sample mean deviation o(1) in expectation. This proof is statistical, allowing large computational cost to find path fractions.

## Lower

Continue a vote at a time only along one predetermined alternating sign sequence, stopping at its first mismatch or h. For r=min(h,ceil(4 ln N)), use F488's lower pair at degree r in the appropriate label model. The laws of all logs of length ≤r agree, since the ordered path probabilities are polynomials of the required kind. For r<h the chance of continuing beyond r under either truth is ≤4^(−floor(r/2)) by grouping pairs. Hence the N-task total variation is o(1). If r=h the distance is zero. At large enough horizon constant F488 gives error gap >1/4. Any procedure has summed expected errors at least this gap times the common data mass.

## Check

Python3.13.12 -B corrected.py reproduces second.txt. Initial diagnostic failed on an unpadded coefficient vector. AMEND.md records the aggregation correction. At most 100 initial cells plus 359716 including replay. All ordered paths through depth nine at signed mean 2/5 satisfy the prefix estimator and norm tests. At depth nine the maximum absolute partial coefficient sum ranges from 385 to 2815 depending on the path. At labeled r=8 and h=16 exact single-panel total variation is about 2.90e−11 on the alternating example. Inference unknown. Next let the designer choose the calibration allocation under a fixed total worker charge.
