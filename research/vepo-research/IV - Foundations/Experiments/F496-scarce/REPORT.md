# How labels and agreement combine at finite sample size

Saved e314685c2c9f8593a6ed93350efe778a7121421b828cdf80458c1f3bf072b640, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 88ce8338d8a1cf6dc7cea3e4c071f17ad888edb4555cb36b0abec03dc2fb09bd. As in F488, use equal truth prior and arbitrary independent shared advantage X. Observe N independent unverified panels and L≤N independent truth-labeled panels, all of width m and sampled independently of outcomes. Put k=min(m,floor(ln N))→∞, d the largest integer 1≤j≤k with φ_k(j)=j ln(e k/j)≤ln L, or zero if none. The minimax horizon for uniform .03 expected absolute error in pricing odd H majorities has order

    m k (1+d)².

This also covers no labels by d=0. For ln L near √k the combined horizon has order m k²/(ln k)², whereas the separate horizons are m k and m k^(3/2). Statistical gains require the sources to describe the same population. The synthesis uses [localized moments](https://arxiv.org/abs/1802.08405), F494's sparse powers and the stability estimate of F495.

## Upper bound

When H≤c₀m use the F489 sample mean plug-in with sufficiently small c₀. Otherwise put K=floor(γk), b=floor(γd), and R=A√(K/m). Fix A large, then γ small enough that R≤1. Approximate f_H(Ru) to .01 on [0,1] by P(u) with even powers through K and odd powers through b. Indeed F494 applies with H replaced by HR² in the estimate. Extend the function for negative log-coordinate t by its value at u=1, which incurs at most a bounded first derivative jump in the weighted transform since √H R exp(−c H R²) is bounded. All other derivative estimates use √H R exp(−t). Here HR² grows at least linearly in K. So the approximation holds when HR² is a sufficiently small multiple of K²(1+b)². This covers the claimed horizon after choosing its constant last.

Use identical screening functions on both sources. Accept a panel when the first half mean of raw signs has absolute value at most R/2. Return zero for a rejection. On acceptance, estimate the even part from unverified raw signs and the odd part from verified correctness signs using disjoint blocks of the remaining replies as in F489. Divide block means by R and use products. The conditional expected sum is the common acceptance probability times P(x/R) since both screens have the same distribution at advantage x.

F495 bounds the even coefficient sum by exp(O(K)) and the odd sum by exp(O(φ_K(b))) if b>0. In the second half use K blocks. Given x=Rt, the second moment of a j-block product is at most (t²+C/A²)^j. As in F489 the independent screening probability for t≥1 beats this growth by exp(−cA²Kt²). Thus the sampling error is bounded by

    exp(C₁K)/√N + exp(C₂ φ_K(b))/√L,

omitting the last term if b=0. Since b≤γd and K≤γk, φ_K(b)≤γφ_k(d) when γd≤K, with the same bound by comparison to φ_{γk} otherwise. Taking γ small makes these terms vanish. Inside the screening interval both bias estimates must be combined before taking absolute values. For t≤1/4, rejection is exponentially unlikely in K. For 1/4≤t≤1 the target itself is exponentially small by the vote tail. Outside the interval both screened estimates have exponentially small conditional means by the preceding second-moment argument. This proves sufficiency. Sol scarce496 independently confirmed the stability order and warned that bounded numbers of tasks do not support such a uniform claim.

## Lower bound

Set J=min(m,64k), r=min(J,64(d+1)). Use the dual pair of F494 for all even powers through J and all powers through r. Scale advantage by a=c√(J/m) with c a small positive constant. Their majority-error gap exceeds .12 at a sufficiently large constant times m k (1+d)² since Ha² then exceeds a large multiple of J²(1+r)².

Their j-moment differences are bounded by a^j |B(j)| using the F494 product at these degrees and F495 normalization. In the Walsh expansion both panel types have squared likelihood distance under fair signs from degrees j>J bounded by

    Σ_{j>J} binom(m,j) a^(2j) ≤ Σ_{j>J} (e c²)^j.

This vanishes if J=m. Otherwise its square root times N is negligible since J=64k. Unverified panels have identical lower degrees. For labeled panels the squared contribution from remaining degrees r<j≤J is at most

    Σ binom(m,j) a^(2j) (C j/J)^(2j) ≤ Σ (C' c² j/J)^j.

Here we used the even factors as in F495. For small enough c this is O(exp(−φ_J(r))) by retaining a geometric factor. If r=J it is zero. Otherwise d<k and φ_J(r)≥64φ_k(d+1)/(1+ln 64)>10 ln L. This exponent also diverges if L is bounded. Thus total variation over both sources vanishes. The common-data argument proves necessity.

## Diagnostics

Python3.13.12 -B offline.py reproduces first.txt. Exact rational block-product moments and screening for test polynomials (1−u)^b, 128 replies, R=1/2. At x=1/4 and b=6 identical screens give expectation 0.008548, while halving the odd-source threshold gives 2.08586. The sum of the two screened second moments is about 174.48. This is a diagnostic for cancellation and variance, separate from approximation of majority error. Charged 12258 terms including replay. Inference unknown. Next ask whether selecting truth checks after seeing the votes changes the minimax horizon.
