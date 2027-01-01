# From exponentially many trial pairs to d+1 numbers

Saved cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 70ba1c831bd7d2441cbe406eace3e8158f6f0f31207150124dbbab1d465cf7df.

In F523 take [8]^d trial positions and independent sources on all four-symbol product boxes. For a real polynomial f(z)=∑_{h=0}^d a_h z^h let F be the symmetric multi-affine polynomial with diagonal f. Equivalently replace each power z^h by the average of products on h distinct coordinates. Write C(f) for the maximum magnitude of F on {−1/7,3/7}^d and M(f)=∑|a_h|.

## Exact reduction

For 0<η≤1 the covariance program T(η) equals the minimum of

    D + η ∑_{h>0}|a_h|,    f(1)=1,   0≤F≤D at every corner.

Average a dual solution over all symbol permutations within axes and over axes. The diagonal prices become D/8^d. Matrix entries at distance h become a_h/(8^d binom(d,h)7^h). On a four-symbol box the restricted matrix times 8^d is a sum of Kronecker products, using identity for equality and (J₄−I)/7 for specified differing coordinates. The latter has eigenvalues 3/7 and −1/7. Thus the full set of local tests is precisely the d+1 corner values. Singletons follow by restriction. Convexity preserves or improves objective. Conversely the same formula constructs a dual solution. The distance-h observation plan chooses a uniform trial, changes h uniform distinct axes to uniformly different symbols, and uses the resulting pair product. This requires no construction of the full layout matrix.

The minimax risk at N tasks with two trials each is therefore within universal constants of

    m_d(η)=min_{f(1)=1} max(C(f),η M(f)),     η=1/√N.

Indeed m≤T since the diagonal mass is bounded by D. Adding C(f) to f then dividing by 1+C(f) gives T≤3m. Equivalently, use a signed pair probe with bias ≤C directly. The constant term may be added without sampling.

## Exponent

At η=ρ^d, 0<ρ≤1, m is submultiplicative in d by multiplying polynomials, symmetrizing their polarizations and using coefficient convolution. The d-th root limit exists and equals the infimum by subadditivity of logarithms. It is unchanged by replacing the two norms with the single weighted complex supremum

    sup_z |f(z)| / min((|7z−3|+|7z+1|)/4, max(1,|z|)/ρ)^d.

One direction is F524. Conversely, Cauchy on the unit circle bounds M by d+1 times the circle supremum. For the other norm put w=(7z+1)/4 and t=w/(1−w). Then (1+t)^d f(z) has coefficients binom(d,j) times the corresponding corner value with j high symbols. Its magnitude is bounded by the weighted supremum times (1+|t|)^d. Use Cauchy at radius j/(d−j). The loss is at most d+1 since j is a mode of Binomial(d,j/d). Use endpoints directly. Sol independently obtained this comparison. Compare the complex methods of [Polyanskiy et al.](https://arxiv.org/pdf/1702.05574). The additional polarization norm arises from the normalized tensor eigenvalues of the source cone. No priority claim.

## Exact finite evidence

Python3.13.12 -B offline.py reproduces first.txt. At ρ=1/3 maximize f(1) with C≤1 and M≤3^d via rational simplex. Its reciprocal is m_d. A feasible row suffices for an upper bound, and termination with nonnegative reduced costs establishes optimality for this norm. Presummed charge 548446 per pass, 1096892 including replay. Pivots capped prospectively. Optimal through tested dimension 10, dimensions 12,16,20 only feasible.

At d=2 the feasible polynomial (343z²−7z−19)/41 has f(1)=317/41, giving root upper bound √(41/317)=0.35964 rounded upward by repetition. At d=10 the bound improves to 0.352094. For comparison the pure signed tensor ((7z−1)/6)^d costs base 4/9 and all-different z^d costs 3/7. Even geometrically balancing their powers gives 0.38118. F524 implies the lower bound exp(1/1000)/3 on the limiting base up to factors vanishing in the root. Thus naive repetition loses exponentially. Inference unknown. Next construct the finite exact sparse pair design with verifiable arithmetic, and seek sharp interpolation behavior.
