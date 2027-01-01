# Setup groups under a verification constraint

Use F102's uniform balanced opening of n names. Reveal one anchor membership, then communicate a choice of partition of the remaining names into g groups of s≥3 names plus fewer than s leftovers. A group avoids setup exactly when it is empty. Every conditional opening after both messages must have single-hit probability ≤n/(2(n−1)) on every set of size at least two. First take g→∞ at fixed s with vanishing per-group errors in the cost target. Information units here are nats. Divide by ln 2 for bits.

**Theorem.** Write P_s for the Bin(s,1/2) distribution. The maximum limiting empty fraction is z*=1/(s+1) for odd s and 1/(s+2) for even s. For 2^(−s)≤z≤z*, the minimum asymptotic message rate per group to achieve empty fraction at least z equals

    R_s(z)=min D(q || P_s)
           q₀=z,   E_q K=s/2,   Var_q K=s/4,   K∈{0,...,s}.

The rate holds both for mutual information after anchor disclosure and for fixed-length communication. It is zero below the displayed interval. In a second limit s→∞,

    R_s(θ/s) → θ ln 2 + (−θ−ln(1−θ))/2       for fixed 0<θ<1.

At the endpoint,

    R_s(z*) = (ln(πs/2))/2 + 1{s odd} ln 2 + o(1).

So obtaining a fixed fraction of the possible saving has bounded communication cost per group. Obtaining the last portion is more expensive. The order of limits matters.

## Converse and moment geometry

By F101 a known anchor and safety fix every individual and pair probability to its uniform conditional value, even given the entire message. For a uniformly chosen complete group the limiting hit count K therefore has the required moments. For odd s use P(K>0)≥(E K)²/E K², tight with all positive mass at (s+1)/2. For even s=2d majorize 1{K=0} by (K−d)(K−d−1)/(d(d+1)). This is tight for masses z*,1/2,1/2−z* at 0,d,d+1. In either case these are the unique endpoint laws.

The opening has entropy gs ln 2+o(g) conditional on the anchor. Given the message, use entropy subadditivity, encoding each count and then a subset of that size. Concavity bounds remaining entropy per group by H(q)+E_q ln C(s,K)+o(1) for the averaged count law. Leftovers cost O(s) bits overall. Take limits by compactness. Convexity of the minimum divergence in q₀ and the zero at P_s show the constraint binds above the baseline.

## Why triple risks do not raise the price

For an interior z above baseline, the minimizer is positive (mix the endpoint with baseline to get a positive feasible point, then use the infinite entropy slope at zero). Lagrange multipliers imply that ln(q_k/P_s(k)) on k≥1 is quadratic. The signed differences q−P_s start positive and have at most three strict sign changes, ignoring zeros. They must have at least three, since a polynomial of degree at most two with roots at the changes could otherwise have a strictly positive sum against the differences, contradicting the moments. A monic cubic with roots at the three changes thus has negative sum against them. Consequently

    E_q C(K,3) ≤ E_P C(K,3) = C(s,3)/8.

This extends by continuity to both endpoints. Indeed mixing the endpoint with baseline gives a feasible approximating sequence and strict convexity identifies the limit. This use of the exponential family is related to [Csiszár's information projections](https://web.mit.edu/course/6/6.291/www/handouts/csiszar_Idiv.pdf). The additional sign change checks an audit constraint outside the entropy optimization.

## Constructing safe posteriors

Fix the anchor status. For each proposed partition, give the leftover names their ordinary uniform-conditional marginal jointly. Do not reveal their sampled hits. Conditional on these, let r be the number of hits left to assign to the gs grouped positions. Then r=gs/2+O_s(1). We need an occupancy histogram h_j counting groups with j hits. For fixed positive optimizing q take h_j=gq_j+O_s(1) so that

    Σ h_j=g,  Σ j h_j=r,   E Σ C(j,2)h_j = g C(s,2) C(r,2)/C(gs,2).

Round bins j≥2 first, then solve for h₁ and h₀. The last discrepancy is bounded for fixed s. Moving between one double plus one empty and two singles changes the last sum by exactly one and keeps both other equations fixed. Mix two adjacent choices if necessary. All affected bins have linear slack. Permute counts uniformly over groups and sample uniformly within groups. Endpoints follow by taking interior approximations and a diagonal sequence.

Individual and pair moments now match the uniform conditional law exactly by symmetry and the fixed total, including all mixed pairs with leftovers. For a triple entirely inside one group the probability all hit tends to at most 1/8 by the sign-change lemma. For any other nonanchor triple it tends to 1/8 since distinct groups see a sample without replacement from a histogram converging to q, and leftover statuses affect only bounded corrections to that histogram. Single-hit probability is the sum of marginals minus twice the sum of pair probabilities plus three times the triple probability. Thus it is at most 3/8+o(1). Larger sets and anchor cases follow from the exact pair and marginal argument of F102. These are guarantees for every published partition. Internal histogram or leftover choices are private.

A uniform random partition recovers the exact prior by symmetry. The number of assignments consistent with each histogram is

    g! ∏ C(s,j)^h_j / ∏ h_j! = exp(g[H(q)+E_q ln C(s,K)]+O_s(log g)).

Hence maximum likelihood ratios to the uniform conditional prior are at most exp(gR_s(z)+O_s(log g)). Following the F102 sampling argument, take that many partitions times g^8, use multiplicative concentration with error g^−2 simultaneously at every opening, and give the sampled posteriors total mass 1−1/g. The one remaining posterior has the same individual and pair moments by subtraction and is pointwise within relative O(1/g) of the uniform conditional prior. Its triple risks have slack and all other tests follow as before. The additional setup cost vanishes per group, with rate tending to R_s(z). No efficient codebook search is asserted.

## Large groups

Split the divergence at zero. The binary divergence between z=θ/s and 2^(−s) tends to θ ln 2. On the positive binomial law let X=(2K−s)/√s. The required positive-branch moments are

    E X=θ/(√s(1−z)),   E X²=(1−θ)/(1−z).

Sol occupancy independently proved the limit with exact integer-support constraints. On compact parameter balls with b<0 the log partition ln E exp(aX+bX²) converges uniformly to that of a standard normal by the central limit theorem, bounded integrands and equicontinuity. Subtract a and b times the two target moments respectively. The limiting objective has a unique strict minimum at (0,−θ/(2(1−θ))). On a small closed ball centered there, a finite-s minimizer is therefore interior for large s. Its gradient enforces both moments exactly. The exponential tilt minimizes divergence by subtracting its divergence from any feasible candidate and obtaining a nonnegative divergence to the tilt. The limit on this branch is the normal variance-change cost (−θ−ln(1−θ))/2. Multiplication by 1−z does not affect the limit.

There is also a discrete transition near saturation. Along either parity, suppose s(1−sz)→d finite and z is feasible. Put V=(d−1)/4. On the lattice of integers for odd s or half-integers for even s let H_*(V) be maximum entropy at mean zero and second moment V. Then

    R_s(z) = (ln(πs/2))/2 + ln 2 − H_*(V) + o(1).

Indeed K conditional on being positive has mean s/(2(1−z)) and variance s(1−(s+1)z)/(4(1−z)²). After subtracting (s+1)/2 these moments converge to zero and V. The binary contribution tends to ln 2. The positive conditional cross entropy against the truncated binomial is at least (ln(πs/2))/2+o(1) by its maximal mass. It is at most that plus o(1) for any such sequence, since the log mass penalty away from center is bounded by C(1+(K−s/2)²)/s. To see this, sum adjacent log ratios within the middle half of the support, then use the trivial s ln 2 bound outside.

Above the minimum lattice variance, the maximum-entropy law is proportional to exp(−βx²) for the unique positive β giving V. Its second moment decreases continuously from infinity to the minimal variance as β increases. Apply the same interior-ball argument now to lattice sums of exp(ax+bx²) on the growing shifted positive supports. Uniform convergence follows by Gaussian tails, and the exact finite moment entropy maxima converge to H_*(V). At the minimal variance use any feasible distributions. Their masses concentrate on the closest lattice points, with equal limiting weights for the two half-integers by the mean. The corresponding entropy upper bound follows by comparison with any fixed β and then sending β to infinity. This yields zero entropy at the odd endpoint and ln 2 at the even one, proving the endpoint formula.

## Evidence and limitations

Python 3.13.12, python3.13 -B verify.py. Floating-point Newton solves for s=31,32,127,128,511,512,2047,2048 and θ=0.5,0.9 and the inner sequence d=5. Standardized first two moment residual sums below 10^−10 and normalized third factorial moments ≤1/8+10^−10. At s=2048 numerical rates .44094 and 1.322863 nats versus limiting .443147 and 1.325125. The endpoint offsets at 2047 and 2048 were .686992 and −.005906. This checks the constrained entropy calculation, not codebook generation. Charged 61263 under 180000. Manifest 08e2450316df9a41016d812bb3c79351a04d6650a1d89e0922bdbfce2943f961. No benchmark or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can one find a small, executable message family which realizes substantial group savings without storing an exponential list of partitions?

