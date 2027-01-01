# One extra smaller record can change the optimal inspection strategy

Saved d4a703757f3aac59aebddf74e71a62ffeb5b401cce518184cb838af18731d756, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c2a2cdc473e195dfc2776ca7e6556ee2df81605515b0772ada6f5c1f1220684d. Same [randomized regret](https://arxiv.org/abs/1401.7043) problem as F334. Uniform population tables for omitting each of m≥1 ordinary checks are known. Tables omitting the two special checks are absent. This time we also lack the table on the m ordinary checks alone. That is the only uncovered table of size n−2.

For n=m+2, threshold above r successes and n−1 adaptive probes, put A=C(m,r), B=C(m,r−1), zero outside range, and p=(A+B)/2^(n−1). Complement all bits and reverse the rule if necessary to make A≥B. Minimax excess ambiguity is exactly

    p (2A+B)/(3(A+B)).

Compared with p/2 when that one smaller table is supplied and uniform, the increase is (A−B)/(3·2^n). Near the extreme A> B>0 a randomized fixed plan cannot attain the new optimum.

## Two layers

For a special pattern x and ordinary pattern y the density relative to uniform is exactly 1+(−1)^(|x|+|y|−r)h(x) with h independently in [−1,1] at each of the four x. Indeed summation over any ordinary bit must cancel deviations and these constraints suffice. A tree leaves C(n−1,r) bichromatic edges. The deviation from p in units 2^−n is the sum of h(lower)−h(upper) across unresolved special edges. Ordinary edges contribute zero.

For each fixed ordinary vector, the first queried special index cannot depend on any special value. At most one special edge out of 00 can remain unresolved and at most one into 11. Their respective ordinary weights must be r and r−1. Thus across all ordinary vectors, the counts are at most A and B. Conversely one may pick any one of two directions for each type or none in the relaxed counting bound. Write vectors of coefficients on 00,01,10,11. They belong to the sum of two triangles with vertices zero and the two oriented edges scaled by A and B respectively.

Symmetric mixtures have coefficients (u,(v−u)/2,(v−u)/2,−v). Every 0≤u≤A, 0≤v≤B is attainable. Inspect one random special bit. On zero omit the other with probability u/A. On one use v/B, arbitrary if B=0. Otherwise omit an ordinary check. Sol two335 observed the switching construction and independently derived the lower bound.

## Certificate

Take u=(2A+B)/3 and v=B. Against arbitrary h the worst excess is the largest one-norm distance from the center to a feasible coefficient vector. It suffices to bound this on the nine sums of triangle vertices by convexity. Distance to zero is 2u. Against a low edge only it is 2A−u+B=2u. Against a high edge only it is 2u. Against both it is at most 2A−u+B by the triangle inequality on the two middle coordinates (maximum when the two middle contributions have opposite locations).

For the converse put equal prior on (−1,−1,1,1), (−1,1,−1,1), (1,−1,−1,−1). The first two each allow zero risk by a fixed special omission. The third has optimum p by ordinary omission since all deviations are nonnegative. The average h=(−1,−1,−1,1)/3 has optimum p−2B/(3·2^n) by any special omission. The difference from average optimum gives 2u in scaled units. Equivalently symmetric strategies incur at least max(2u',2(A+B)−u'−v') on those laws for parameters u',v'. Equality forces v'=B and u'=u. Fixed mixtures satisfy u'/A=v'/B when B>0, impossible if A>B>0. Symmetrization preserves fixed mixtures.

## Finite controls

Python3.13 -B bounded.py reproduces second.txt, all smaller thresholds through n=12 including ties, complements by symmetry. The independent oracle uses ordinary successes and observed count plus special partial assignment, minimizing recursively over ordinary or special inspection. All 16 sign choices checked. The script realizes the center alternatively by switching to ordinary omission with probability (A−B)/(3 C(m−1,r)) if an initial m−1 ordinary checks show r successes. This deletes low edges alone. The denominator dominates because C(m−1,r)=A(m−r)/m and r≤(m+1)/2, with a zero numerator in the extreme tie at m=1. First offline.py completed through 15 then hit its 850000 guard on 16. Preserve first.txt and first.err. Two bounded passes of 327200 each keep aggregate below 1800000. Inference unknown. Next test layer counts and matching obstructions at arbitrary missing width.
