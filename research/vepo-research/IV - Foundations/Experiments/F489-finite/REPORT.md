# Pricing a much larger vote with finitely many tasks

Saved 7763fed1199f06539d66a895203e33bb9911d9af8c773f414c90f1aace9f04f4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7c7a5e688c286ff8683ab4333aa3338e4152aca16a94de675a48cb7b3cc31645. Use F488 with N independent tasks, each with m votes. Set k=min(m,ln N). As m,N grow, to estimate the average error of an odd H-vote majority to expected absolute error at most .03 uniformly over the distribution of advantages, the attainable horizon up to absolute constant factors is

    m k³ with labels,    m k without labels.

That is, all H below a sufficiently small multiple work and none above a sufficiently large multiple do. Even under this model the exact-law horizon of F488 requires exponentially many tasks for a constant fraction of it. [Han, Jiao and Weissman](https://arxiv.org/pdf/1802.08405) motivate local moment matching, and [Vinayak et al.](https://proceedings.mlr.press/v97/vinayak19a/vinayak19a.pdf) address binomial mixture recovery. Here we specialize localization to the endpoint versus interior geometry of one software forecasting decision. Constants from this order proof are unsuitable for deployment.

## Lower bound

Put h=min(m,ceil(4 ln N)). Use F488's two distributions matching the relevant moments through h. When h=m keep them unchanged. Otherwise scale x by a=c√(h/m) with a sufficiently small fixed c. On the space of m independent fair signs, a task at signed mean s has likelihood product ∏(1+s v_i). Under labels orient votes by truth, so s=x. Without labels s is ±x equiprobably. In either case the two mixtures agree on the coefficients through degree h. By orthogonality of products of signs, squared L² distance between their likelihoods is at most

    4 Σ_{j>h} binom(m,j) a^(2j) ≤ 4 Σ_{j>h}(e c²)^j.

Thus total variation for N panels is o(1), by summing single-panel bounds for small enough c. When h=m it vanishes. The positive law still places at least 15/19 on zero, while the negative law has minimum advantage of order a/h² or a/h respectively (use a=1 for h=m). Hence F488 gives an error gap exceeding 1/4 at the claimed large H, since h and k are comparable. On the common mass of both data laws any estimate incurs summed absolute error at least that gap. This gives a worst-case lower bound greater than .03.

## Upper bound

Let T_i be signed votes, oriented by truth with labels, and raw otherwise. Given signed mean s, these are independent with |s|=x. For H≤c₀m use f_H of the absolute panel mean. Its bias is at most a constant times √(H/m) by F488 and root mean squared error of the sample mean. Average over tasks. Fix c₀ small enough to make this bias below .01.

For H>c₀m put d=floor(γk), R=A√(d/m), with A large and then γ small, so R≤1. Approximate f_H on [0,R] by P(s)=Σ b_j(s/R)^j of degree d with labels. Without labels approximate f_H(|s|) on [−R,R] by an even polynomial. F488's angular convolution now gives respective errors bounded by

    C √R H^(1/4)/d,    C R √H/d.

For the first bound use |ds/dt|≤√(Rs). Thus a sufficiently small horizon constant gives error ≤.01. The coefficients satisfy Σ|b_j|≤exp(C₁d) with universal C₁. Indeed on the scaled interval the polynomial has norm ≤1, hence Chebyshev expansion coefficients bounded by two, and the recurrence for the cosine polynomials in u or 2u−1 bounds their coefficient sums by a fixed exponential.

Screen using the first half of each panel. Accept when its absolute mean is at most R/2. Return zero otherwise. From the second half form d disjoint blocks each of length r=floor(ceil(m/2)/d) and use the product of the first j block means divided by R^j to estimate (s/R)^j, with empty product one. Apply the coefficients b_j. Each product is unbiased, with conditional second moment at most

    [(s²+1/r)/R²]^j ≤ (t²+C₂/A²)^j,   t=|s|/R.

By the L² triangle inequality the polynomial estimator's second moment is bounded by exp(C₃d)(1+t)^(2d). For t≥1 the independent screen accepts with probability at most exp(−c₁A²dt²). Fix A to dominate the entire growth term so that the screened second moment there is ≤exp(−2d). At t≤1 the second moment is at most exp(C₄d). Choose γ sufficiently small that this divided by N vanishes. All these constant choices can precede the choice of horizon constant.

For t≤1/4 the rejection probability is exponentially small in d by concentration. For t≥1/4 the target is at most exp(−HR²/32), also exponentially small in d. On t≤1 the resulting bias is ≤.01+o(1) by independence of the two halves. Outside, the bias is o(1) by the screened second moment. Averaging completes the proof. Sol finite489 independently proved the same schedule using subset products.

## Check

Python3.13.12 -B offline.py reproduces first.txt. Exact panel count total variations, including the h=m control, and block-product expectations and second moments by exhaustive enumeration. With 64 votes, six matched moments and scale 1/8, even 1000 tasks have total variation at most 0.000272 in the unlabeled example. For H=36865 the error gap exceeds 1/4 analytically. The high H values in the output are sufficient separations, not fitted thresholds. Charged 56116 terms including replay. Inference unknown. Next construct a finite confidence interval that can actually rule in or rule out a purchase.
