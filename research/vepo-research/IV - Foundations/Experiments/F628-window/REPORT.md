# The efficiency of two batches is a stopping window

Saved 75e23c92be777760b3809a72eb6ceb60c49315fac8a200a86299fd1968a28f4d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4f85cdb102da463439e9dfa6c70c42c8621cb03b02b66e83ead5cbc55c39cd7d.

Use F627 with m pairs, z isolates, budget K=2m+r, d=z−r>0 and n=K+d. Efficiency means success probability divided by that of the best fully sequential rule. A high ratio can coexist with extremely low absolute success.

## A conditional distribution

In a uniformly random order let T count the positions before the (r+1)th isolate. Sequential success E means that this prefix meets every pair. Conditional on E, exactly S=K−T pairs are singletons in that prefix. For s=0,...,m,

    w_s = Pr(E,S=s) = C(z,r) C(m,s) 2^s d / [C(n,K−s)(d+s)].
    w_(s+1)/w_s = 2(m−s)(d+s) / [(s+1)(2m+r−s)].

Choose prefix members then require an isolate next. The best two-batch policy with initial size b has efficiency

    E[ 1{b≤T} C(b,S)/C(T,S) | E ].

Indeed b>T has too many misses. Otherwise buy every revealed mate and use all remaining places in the second batch on unknown vertices in permutation order, skipping mates. This realizes the optimal conditional probability by symmetry. Every endpoint of an untouched pair must occur before the (r+1)th isolate, and this suffices. Equivalently E holds and all singleton positions lie in the first b. These positions are uniform in the prefix conditional on E and S. Sol independently checked this coupling.

## Two regimes

For d≫m(m+r+1), the backward weight ratio is at most m(m+r+1)/(2d)=q. For q<1 the last term has conditional mass at least 1−q by summing a geometric series. Taking b=K−m therefore approaches efficiency one.

Now take d/m→δ>0 finite and r/m→ρ≥0 finite. Let x in (0,1) solve x²+(2δ+ρ)x=2δ and write

    λ = 1/(1−x) − 1/(δ+x) + 1/x − 1/(2+ρ−x).

The best efficiency is asymptotic to

    (2+ρ−x)/x · sqrt(λ/(2πm)).

This is a [local limit](https://doi.org/10.1016/0097-3165(73)90038-1) argument from the displayed ratio. The ratio is eventually decreasing since (m−s)/(2m+r−s) and (d+s)/(s+1) both decrease. Its crossing is at m times the root using the current d/m,r/m up to O(1). The derivative of the log limiting ratio at that root tends to −λ<0. Multiplying ratios out to a displacement u√m from a mode gives weight relative to the peak tending to exp(−λu²/2), uniformly for bounded u by Taylor expansion. On a fixed small fractional neighborhood the log derivative in s is bounded above by −c/m, giving a summable Gaussian envelope on this scale. Beyond that neighborhood monotonicity gives exponentially small total relative weight. Hence normalized peak mass is asymptotic to sqrt(λ/(2πm)).

Write j=T−b. The binomial ratio for j≥0 is a product of j terms 1−S/(T−i), i=0,...,j−1. Near the center for fixed j it tends to (1−x/(2+ρ−x))^j. For S≥xm/2 the product is uniformly bounded by a summable geometric tail. The smaller S have exponentially little mass. Bounding each central term by peak mass and summing, then shrinking the fractional neighborhood, gives the stated upper constant. Taking b=K minus a mode attains it because each fixed j then samples asymptotic peak mass.

## Checks

Python3.13.12 -B -P offline.py. The first trial omitted r from the ratio denominator. The second failed to account for the m−1 index of the final forward ratio in the dilute bound. Both kept and charged. The corrected trial matched exact F626 conditioning at every b on 112 parameter triples. For d=m,r=1 Sol also derived the mixture variance 2−√3 via the rank of the second isolate. At m=512 the rescaled optimum was 1.339225, approaching 1.334887. For d=m³ the singleton-only conditional mass reached 0.999020. Larger central examples use rescaled floats. 1119480 inclusive units. Inference unknown. Next resolve the difference between exact and asymptotically sufficient feedback depth.
