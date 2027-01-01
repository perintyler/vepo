# Uniformly estimating a finite empty subset

Saved b05a0940e9084628d15791cc205f093d52811671a7fa16f472ab958f69a7096e, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence fc4bb240ab8712f8acd9cac061dfea8a2b8b579b074b9cdfc65cb9631179869d.

Let k>t≥d≥1, j the number of flags in a latent uniform k-subset. Replace the power approximation in F580 by

    P(j) = T_d((k+1−2j)/(k−1)) / (1+T_d((k+1)/(k−1))).

The uniform error for the indicator j=0 on {0} union [1,k] is exactly E=1/(1+T_d((k+1)/(k−1))). This balances underestimation at zero with positive and negative extrema on the interval. Any better polynomial of degree ≤d differs with strictly alternating signs at zero then the d+1 extrema and hence has too many roots. The normalization dividing by T_d alone loses strictly. Since arcosh((k+1)/(k−1))=2 atanh(1/√k)≥2/√k, E≤2 exp(−2d/√k). This is the classical Chebyshev construction for approximating OR, related to [Paturi's symmetric-function theory](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/Paturi_1992_stoc.pdf). The use here is a bounded count estimator charged for sample error.

## No extra range factor

In x=1−2j/k, the numerator is T_d(x+(1+x)/(k−1)). Its finite Taylor expansion has nonnegative Chebyshev coefficients. Differentiation preserves this cone since T'_a=a U_{a−1} and the second-kind polynomials expand as twice the same-parity first-kind polynomials down to index one or two, with constant one for even indices. Multiplication by 1+x preserves it by the cosine product rule. After normalization the sum at x=1 is 1−E. Thus F577 bounds the Bernstein score range by O(exp(2d²/t)) for d≤t/2. The F580 stochastic conversion contracts that range. The t+1 triangular equations there can be solved directly on values P(0)..P(t), since the transformed score is unique.

## Discreteness and sampling

Sol independently gave the proof and noted the discrete counterexample. At k=4,d=2 discrete minimax error 1/6 improves 9/50. Through t=3 the resulting score range at t=3 increases from 16/15 to 10/9. Offline, enumerate d+1 positive integer interpolation nodes and minimize the sum of absolute extrapolation weights at zero. This bounds the value at zero for all polynomials bounded by one on 1..k. Alternating signs attain this bound on the chosen nodes. Verify the polynomial stays within one at every integer, giving matching lower and upper for each case after balancing. Across 49 triples with k≤10 and d≤4 the discrete error strictly improves in 27, the score range increases in 26. Better worst bias need not yield a tighter finite-sample interval. No unverified claim of discrete optimality elsewhere.

Python3.13.12 -B offline.py. 151440 inclusive units. Inference unknown. Next implement the triangular estimator with sample-size-dependent degree choice and exact two-batch global verification.
