2026-12-19T16:49:57Z

# Independent capacity challenge

Let B(y,k,x) be the maximum u with A(u,y−1,k+1)≤x. For all y≥2 and k,x≥0, the attempt capacity B and the two vector capacities satisfy

    C(y,k,x,true) ≤ C(y,k,x,false) ≤ B(y,k,x)
        ≤ C(y,k,x,true)+1.

In fact the two finite vector capacities are each eventually affine in k at fixed x,y, with common integer slope m=ceil((x+1)/(y−1)). The attempt capacity has the same property. For any k and any of these three capacities V,

    mk+x ≤ V(y,k,x) ≤ mk+min(x+y−1, 2x+1).

## Capacity comparison

Invert the two constraints of the attempt recurrence for each first batch size q. The success leaves budget x, and the failure leaves budget x+1−q. Thus for y≥2,k≥1,

    B(y,k,x) = max over 1≤q≤x+1 of
        q + min(B(y,k−1,x), B(y−1,k,x+1−q)).

A candidate with residual capacity zero corresponds to a valid batch of exactly q. Every finite capacity bounds an initial segment of feasible unknown counts, since an algorithm for a larger instance can simulate the extra paths as healthy. At y=1 all three capacities are infinite in the states used by this recurrence (k≥1). For y≥2,k=0, B and the initially inactive vector capacity have value x+1, and the known-active vector capacity has value x. The common update and the known-active second child of the vector recurrence propagate ordering and a difference of at most one by induction on y+k. The potentially different y=1,k=0 boundaries never enter the update.

## Linear growth and bounded error

Write t=x+1. At y=2 the second child is infinite, so each update adds exactly t. At y≥3 use the induction hypothesis on y to compare with the child slope m'=ceil((t+1−q)/(y−2)). The choice q=m has m'≥m and residual budget x'=x+1−q. For the lower bound, the first term gives at least mk+x, and the second gives at least mk+x'+q=mk+x+1.

If q≤m, the first term establishes the upper bound at k by induction from k−1. If q>m, the inequality t≤(y−1)m implies t+1−q≤(y−2)m, so m'≤m. The child term gives each stated upper bound, since x'+y−2+q=x+y−1 and 2x'+1+q≤2x+1 for q≥2. The three finite base values lie within these bounds.

## Eventual exact slope

Induct on y starting with the exact update at y=2. For fixed x,y, each of the finitely many second-child capacities is affine for all sufficiently large k. For a given V write R_k=V(y,k,x)−mk. This is an integer in a fixed bounded interval. After subtracting mk from the update and using the affine children, any option with m'<m eventually lies below the entire interval and can be dropped. When m'>m, the second term eventually exceeds the first for every R_{k−1} in the interval and can be dropped from that minimum. Equal child slopes contribute constant second terms. Hence for all sufficiently large k the update for R_k is the same nondecreasing function of R_{k−1}. The first step of this autonomous update determines whether all subsequent steps are weakly increasing or weakly decreasing. A bounded monotone integer sequence stabilizes, giving the exact per-call increment m eventually.

The ceiling is essential. At y=3,x=3, balancing fractional slopes would give a per-call slope of 5/2 from q and 5−q, while integer choices force slope 2. At fixed x,y the vector state distinction contributes at most one unknown to total capacity, even during the transient.

Paper-only derivation from the two stated recurrences. Zero executed mathematical transitions, verification tests, native builds, or external research calls. Inference cost unknown.
