# When overlapping recovery choices become essential

Use h tasks, all required, floor(h(ln h+z)) workers for fixed real z. Two waves with arbitrary ex ante split. Workers each attempt one task iid from a common distribution within their wave. A controller sees all first attempts and selects one of K arbitrary common second laws. Fresh draws. No other signal. Independent public coins may be fixed. Take h→∞ first at fixed K, then K→∞. Write λ=exp(−z).

* If the K later supports are pairwise disjoint, optimal success tends to **(1+λ) exp(−λ)**. This ceiling holds even as a uniform upper bound in K in the first limit.
* Already at z=0, 66 overlapping choices achieve limiting success 0.761363…, exceeding the disjoint ceiling 2/e=0.735759….
* For unrestricted menus let B=ln K in nats and let N>1 solve N ln N=B. For the optimized probability of any miss, the negative natural log satisfies

      −ln error = B + (z−1) N + O_z(B^(3/4)).

The last statement holds for both limiting upper and lower envelopes as h→∞. In particular success approaches one. The error estimate resolves every fixed inverse-log order relative to B, since N is kept implicit. There is no claim of uniformity when K grows with h.

## Disjoint supports

Enlarge the two wave lengths to independent Poisson counts, adding h^(2/3) to each mean. Original prefixes are present except with probability o(1) by Chebyshev, uniformly over splits. The controller can use the original first prefix and count every surplus attempt towards completion. The larger experiment therefore gives an upper bound on success up to o(1). Counts per task are now independent Poisson within each wave.

Let A be minus log probability of complete coverage from just the first draws, and D_j the same after fixed arm j. Work with positive first intensities and extend by continuity. If first intensities are a_i and second intensities x_ji, then

    D_j = sum_i −ln(1−exp(−a_i−x_ji)) ≥ sum_i exp(−a_i−x_ji) ≥ λ_h,

where λ_h=h exp(−mean total intensity)→λ. The reductions R_j=A−D_j are nonnegative and sum to at most A by disjointness. Any two counterfactual completions require the first wave already complete. Thus success is bounded above by their union,

    exp(−A) [1 + sum_j (exp(R_j)−1)].

Let t=A−λ_h. Each R_j≤t. Bound exp(R_j)−1 by R_j(exp(t)−1)/t by convexity. Substitution gives at most exp(−λ_h)[1+λ_h(1−exp(−t))/t], with continuous interpretation at zero. This proves the ceiling.

For attainment reserve floor(h/√K) workers. Draw uniformly first, and after a single miss choose its group from K balanced disjoint groups and draw uniformly there. The first miss count tends to Poisson(λ exp(1/√K)) by the usual factorial moments. Conditional on one miss the chance of hitting it tends to 1−exp(−√K). Counting only zero and one miss gives the ceiling as K grows. Sol disjoint derived this sharp comparison.

## A concrete separation

At z=0 partition into twelve balanced groups. Reserve h ln(3/2) draws up to rounding, uniform first. A choice is uniform on the union of any two groups. When the misses occupy at most two groups choose such a union containing them. First counts of missing tasks in these groups converge jointly to independent Poisson(1/8), by factorial moments. Under a chosen arm any fixed set of k misses is repaired with limiting probability [1−(2/3)^6]^k, by inclusion-exclusion. Truncate to bounded counts and let the truncation grow. Setting x=[1−(2/3)^6]/8 and y=exp(x)−1, limiting success is

    exp(−3/2)(1+12y+66y²).

Indeed each occupied group contributes its positive Poisson series with the hit probability built in. Substituting x+x²/2 for y still gives the parenthesis above 33/10≥2 exp(1/2), by a rational comparison and a geometric bound on the exponential series from degree two. Thus 66 overlapping choices strictly beat every disjoint menu.

## Layered construction for the reliability exponent

The mechanism is that rare larger miss counts need a different list size. A single fixed support fraction does not follow from the converse. Put L=ln B, B'=B−4L and let N' ln N'=B'. Reserve h b workers up to rounding with

    b=(ln N'+z)/(1+ln N').

For large B this is positive and tends to one. Uniform first draws leave a limiting Poisson count with mean μ=exp(b−z). For each integer 1≤k≤floor B build floor(K/floor B) independent supports of size floor(h exp(−B'/k)), using a uniform distribution on each. Given k misses use any support in that layer containing them. If unavailable, or on overflow, charge failure. This uses at most K arms. The controller knows the list sizes and ordering ahead of time. The arm index alone specifies its support.

For each fixed k-set the per-support containment probability tends to exp(−B'). Averaged over the books, the no-cover probability is at most exp(−Ω(B³)) in the first limit. Some deterministic book performs at least as well as average. Conditional on coverage, failure is at most k exp(−b exp(B'/k)) in the limit by union bound. Poisson mass at k is at most exp(−k(ln k−b+z−1)). This is a random covering argument, compare [Kostina and Verdú, Theorem 9](https://arxiv.org/pdf/1102.3944).

The exponent after multiplication is bounded using the strictly convex function on k>0

    k(ln k−b+z−1) + b exp(B'/k).

Its derivative is zero at N' by the chosen b. Its minimum there is B'+(z−1)N'. The Poisson tail above floor B is exp(−Ω(B ln B)). Summing the layers including their k factors loses O(L) in the exponent. Replacing B',N' by B,N costs another O_z(L). This proves the achievable side.

## Converse for arbitrary first laws and splits

Use the Poisson enlargement above. Write q_i=exp(−a_i) for the first miss probabilities and b for the second mean count divided by h. Then

    mean_i ln(h q_i)=b−z+o_h(1),    mean_i x_ji=b.

Neither b nor the individual intensities are assumed bounded as h grows. Treat all o_h errors at fixed K before taking B large.

**Remove common work.** Discard arms with sum_i q_i exp(−x_ji)>4B. Each has unconditional probability at most exp(−4B) of completing when always selected, by the product formula. Thus replacing every discarded choice by an arbitrary retained arm costs at most exp(−3B) in success by a union bound over hypothetical successes. If none remain, the result follows immediately.

Put r_i=(ln(h q_i)−3L)_+, and independently thin the miss indicators by keeping each miss with probability exp(−r_i). On each retained arm use intensities y_ji=(x_ji−r_i)_+. This can only improve success. Indeed conditional on the original history and chosen arm, independent thinning followed by fresh attempts leaves each miss with probability exp(−r_i−y_ji)≤exp(−x_ji), independently. Even the original history may be retained for choosing the arm. On retained arms

    mean_i (r_i−x_ji)_+ ≤ mean_i h q_i exp(−x_ji)/B³ ≤ 4/B².

Take d=max(1/B,b−mean r+4/B²). Then all remaining arms have mean load ≤d. The thinned probabilities q'_i satisfy h q'_i≤B³, so d≤4L for large B and mean ln(h q'_i)=d−z+O(1/B)+o_h(1). The last estimate uses nonnegativity of the retained arms' mean loads. This prevents a large common recovery effort from masquerading as discretionary work.

**Clip once more.** Independently thin to q''_i=min(q'_i,B^(3/4)/h). If at least h B^(−1/4) coordinates reach this cap, choose that many up to rounding, ignoring the others. Their common miss probability gives limiting mean B^(1/2). Consider exactly

    k=ceil((B+4L)/ln(B^(3/4)/(5L²)))

misses on these coordinates. They are uniform there. For any arm at most h·4L²/B tasks have rate at least B/L. Their fraction in this subpopulation is at most 5L²/B^(3/4) for large h. Union over arms leaves at most B^(−4) probability of containing all k misses in any such high-rate list. Otherwise failure probability conditional on the thinned mask and chosen arm is at least exp(−B/L). The exact k probability costs (2/3+o(1))B in negative log by Stirling, since k∼4B/(3L). This gives a stronger error lower bound than required.

In the remaining case the second clip reduces the mean log by at most 3L B^(−1/4). All probabilities are bounded by B^(3/4)/h.

**A rare mask that defeats every list.** Take n=ceil N and threshold T=d exp((B+4L)/n). Lists of rates ≥T have fraction ≤d/T. At most exp(B)(d/T)^n=B^(−4) of all n-subsets lie in any list. For a uniformly chosen n-subset, the expected sum of ln(h q''_i) over it equals n times the mean. Each such sum is at most 3nL/4. Conditioning on being outside every list therefore leaves conditional average at least

    n[d−z−O_z(L B^(−1/4))+o_h(1)].

This requires no uniform lower bound on individual probabilities. Apply Jensen to the exponential of that sum. Since the thinned indicators are independent, the probability of exactly n misses forming one of these outside sets is at least

    (1−B^(−4)) binom(h,n) h^(−n)
      × exp(n[d−z−O_z(L B^(−1/4))+o_h(1)]) × exp(−2 B^(3/4)).

The last factor bounds the cost of no additional misses using the clip. This counts exact masks, avoiding any multiplicity from supersets. Regardless of earlier observations, every available arm leaves some missed task with intensity below T. Multiply the last bound by exp(−T). In the h limit the factorial factor becomes 1/n!. Finally

    T=d n+O(L²),     ln(n!)=B−N+O(L).

Indeed B/n=ln N+O(L/N), d≤4L. The d n cost cancels, and n L B^(−1/4)=O(B^(3/4)). Restoring the discarded-arm allowance and the vanishing Poissonization error yields the claimed exponent bound. At ordinary uniform first sampling the rare masks are literally uniform conditional on count. Here uniformity was used only as a counting measure.

## Controls

Sol reliability independently derived the leading achievable exponent and a uniform-first converse. A skewed example exposed why a cardinality-only argument fails. Sol clip_audit checked the thinning and conditional Jensen proof at the original second-order precision. The later sharper power clipping, use of N and convex minimization are lead refinements. See REFINE.md. No absolute novelty claim.

Python 3.13.12, deterministic seed 38, run python3.13 -B rate.py. Exact rational test of the 66-arm separation. Additional checks of the transfer and chord inequalities and continuous exponent minimization. Total charged 44648 including reserve under 160000. No construction of the exponentially large books, timings or measured inference cost. Evidence e77e0e850315a818d98e27cecdd05e10f974e1d5fc9f5a83fba8ff954fdd0bd3. Private Delta 1e50245af97eba79149322beb717679fd999066e6045f7a162a3f515911fc05e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6.

How much overlap in dispatch permissions is needed to attain the reliability exponent?

