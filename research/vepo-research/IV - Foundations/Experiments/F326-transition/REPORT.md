# Where matching lower marginals cease to permit complete disagreement

Saved 6622dba79ada3ea114a638927d28c740fd18ee231bb1d6c858f5db50e1e3a0ad, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence daff6d2995bbd2af1be3e127ca7b11ef1ea4a6aab179d964878cc02feb07f541.

For n≥3 binary inputs the maximum real polynomial threshold degree of an order-convex predicate is ceil(n/2), except possibly when n≡2 mod 8. In the exceptional dimensions it is either n/2 or n/2+1. The equivalent population statement is that agreement on every marginal table through the stated degree forbids a gap of one in ambiguity for any specified n-check batch. This result concerns attainment of a unit gap. It makes no quantitative claim for smaller gaps. Compare [polynomial threshold degree](https://www.cs.cmu.edu/~odonnell/papers/ptf-extremal.pdf).

## Equivalence and lower side

For convex A in the order by inclusion, map a subset x to its vector of all monomials through degree k. If the convex hulls of the images of A and its complement are disjoint, a strict linear separator gives a degree-k sign polynomial. Otherwise two probability measures supported on opposite sides have identical moments through degree k. F325 shows every such A is an ambiguity event and gives examples with identical moments through floor((n−1)/2) when n is odd. For even n use the preceding odd dimension and an irrelevant extra bit. This proves the lower bound.

## Upper side

Take k≥ceil(n/2) and suppose ν is such a difference of measures, positive on its support in A and negative outside. The total on each face of codimension ≤k is zero. Any negative support at rank ≤k must have a positive superset. At rank ≥n−k it must have a positive subset. Both together contradict convexity. Thus every negative support above a positive has rank >k and every negative below one has rank <n−k.

Define t as the maximum of k−|x| and |x|−(n−k) over positive support x. By reversal take x with |x|=k−t. If t=0, n=2k and positives are central while negatives are elsewhere, impossible by the second moment about k. For t>0 let d be the largest odd integer ≤t. Test against

    1[z⊇x] ∏_(j=1..d) (|z|−k−j).

This has degree ≤k. On the cone it is strictly negative at x and nonnegative on every negative support point. Thus some positive y above x has rank ≥k+d+1. Yet positive ranks are ≤n−k+t. This forces n=2k, t even and |y|=k+t. The whole interval from x to y is positive or zero by convexity. It contains positive mass, so its face codimension n−2t must exceed k. Hence 2t<k. Sol transition326 verified this even-dimensional argument independently.

One further polynomial on the cone, now using all t roots k+1 through k+t, is nonnegative on all integer ranks and strictly positive at x. There must be a negative support point above rank k+t to balance it. In particular the total signed mass by rank is not identically zero.

The sequence of signed layer totals must have at least k+1 sign changes after removing zeros. Otherwise a polynomial with one root between successive sign runs and appropriate overall sign would contradict the first k moments. Positives can occur only on 2t+1 central ranks and the two exterior tails are nonpositive, giving at most 2t+2 changes. Combined with 2t<k this forces k=2t+1. Since t is even, n≡2 mod 8. This proves the stated theorem. Any unresolved example must also attain the maximum change count, including positive net mass at every other rank from k−t to k+t.

## Verification

Python3.13 -B offline.py in this directory. Dynamic programming over possible signed layer patterns and integer polynomial checks for n=3 through 100 left precisely 10,18,…,98 at the predicted radii. No survivor one degree higher. First pass 707364 units with one replay reserved under 1500000. This relaxation does not construct actual measures. Inference unknown. Next constrain the joint incidence of positive extremes in the remaining dimensions.
