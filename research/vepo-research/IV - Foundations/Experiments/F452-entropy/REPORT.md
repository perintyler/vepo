# Verification cost in the critical window

Saved 00b75af7cd6dc83498b1a1bf58e5bf67cbe6390648ebd51aedd1d76d65b03c09, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1421a05414db6b66c7785f96e2e73cd6bdbd61e2c6e4154975de25eace70e36e. F450 graph and observations. Write q=2p(1−p), fixed 0<p<1, t=cq with |t−1|≤K n^(−1/3) at fixed K. The conditional entropy E log2 F and the minimum expected number of extra direct site reads for exact recovery are both

    (ln n)/6 + O_(p,K)(1).

The natural logarithm on the right counts binary choices of orientations. The result permits unbounded computation. The annealed log2 E F at t=1 has the larger leading coefficient 1/(4 ln 2) by F451.

## Lower bound from isolated short cycles

Set L=floor(n^(1/3)). Expected simple alternating cycle count through length L is Σ_(l=3)^L (n)_l t^l/(2l n^l) = (ln L)/2+O(1). The falling-factorial error is O(l²/n) and the tilt error O_K(l/L). Condition on one such cycle of length l. Another intersecting simple cycle through L requires an excursion using fresh edges between two vertices of the original cycle, possibly the same vertex. For any specified endpoints the expected number of alternating trails of length j on fresh edges is at most n^(j−1)(c/n)^j q^(j−1)=t^j/(qn), ignoring endpoint constraints. Thus the expected number of short cycles having any intersection is O(Σ_(l≤L) l² L/(ln)), where the denominator inside the sum means l times n. This is O(L³/n)=O(1). The isolated short cycles flip independently. This lower-bounds entropy and therefore expected reads.

## An edge is seldom variable

For two fixed vertices the probability of an alternating trail between them is O(n^−2/3). Shorter than 2L follows by the previous first moment. A longer trail has disjoint length-L end segments. Here is a bound on the probability of a length-L trail from one vertex, without assuming it reaches graph distance L.

Independently on each unordered pair draw a Poisson number of edges with mean ρ=−ln(1−c/n). Use iid endpoint bits with probabilities π_0=1−p, π_1=p. Retaining the first edge when there is one gives the original model. In the dominating model the four mark-presence flags per pair are independent by Poisson splitting. Require no reuse of unordered pairs in a trail. Let s_j(b) be the probability a length-j trail starts with incidence bit b and set s_0(b)=1. Write u_j=Σ_h π_h s_j(1−h).

For each possible first step and opposite mark h, require its flag and a continuation avoiding that pair, starting with 1−h. The two events are independent and have product probability ≤ρπ_bπ_h s_(j−1)(1−h). Failures of the different extensions are decreasing events in independent flags, hence positively associated by Harris's inequality. Therefore, using ln(1−x)≥−x/(1−ρ) on 0≤x≤ρ<1,

    s_j(b) ≤ 1−exp(−Aπ_b u_(j−1)),    A=(n−1)ρ/(1−ρ).
    u_j ≤ 1−exp(−g u_(j−1)),           g=Aq=1+O(1/L).

The second inequality uses concavity. From 1/(1−exp(−x))≥1/x+1/2, iteration gives u_L≤2 max(1,g^L)/L. Since π is fixed the one-end probability is O(1/L). The [BK disjoint occurrence inequality](https://www.cambridge.org/core/journals/combinatorics-probability-and-computing/article/abs/proof-of-the-van-den-bergkesten-conjecture/8732DD27B55177AA737CC41A423186F2) gives O(1/L²) for both disjoint segments. Sol entropy452 independently identified the two-end reduction and pointed out why breadth-first radius alone fails. Conditioning on one existing edge, its variability requires such a trail between its ends without that edge by F449. Removing the edge only reduces this event.

## Upper bound by deleting a small random fraction

For any fixed observation, the affine dimension over the reals of its compatible binary vectors is at least log2 F, since projection to pivot coordinates is injective. That many direct reads suffice. For any true vector this dimension is at most the number of alternating closed trails modulo rotation and reversal. Every difference from that vector decomposes into the signed differences for edge-disjoint trails by F449. Coordinate selection can be done from the observations alone by enumerating the set of compatible vectors.

Independently thin to t₀=1−(K+2)/L for large n. Reveal the removed edges, reading just one endpoint if variable, using observed parity for the other. Expected cost is O(n/L) removed edges times O(n^−2/3) variability probability, hence O(1). Subtract their contributions, then use the residual instance alone. Marginally it has the thinned law. Its expected dimension is at most Σ_(l≥3)t₀^l/(2l)=(ln L)/2+O(1) by F450. Even the original affine dimension is at most the number of variable removed edges plus the residual dimension for a fixed read outcome only if conditional dimensions control the whole span, which need not hold. The two-step read argument requires no such assertion.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Floating-point checks of the two-type product recursion, scalar envelope and finite bounds for n=L³ with L from 8 to 4096, p in {0.1,0.5}, t=1+δ/L for δ in {−1,0,1}. At p=0.5, δ=0, L=4096 the one-end upper bound times L is 3.99554, the two-end upper bound times L² is 19.96386. The additive constants from thinning are loose. This evaluates inequalities rather than random instances. 982656 units including replay. Inference unknown. Next determine critical fluctuations and the scope for nonadaptive reads.
