# A joint capacity law for parallel evidence acquisition

M≥2 persistent candidates offer independent fresh signs. One has mean ρ∈(0,1/2], the others are fair. A trial takes one of K predesigned panels each sampling at most b distinct candidates once. Assume 1≤b≤M and K≥ceil(M/b). An executor sees at most B total command bits as in F222 and no outcomes. Given the shared random seed there are at most 2^B command transcripts, including any variable lengths, timing and framing. The controller gets the measurements, can change its allocation only between R≥1 batches, and retains the estimate. Trial cost T is worst case. Require success at least 0.8 at every location. Count logical bits and trials, ignoring return traffic and computation.

Write D=Kb/M, L=min(b,log₂(2D)), and ℓ_R(M) for R iterates of x↦max(1,ln x). Optimize over menus and procedures. With uniform absolute constants,

    T = Θ(ρ⁻² [ln M + (M/b) max{ℓ_R(M), ln(b/L), ln(M/(B+1))}]).

This is the maximum, up to constants, of separate constraints on latency, exposure, menu, command and interaction depth. For instance a polynomial-size menu can be nearly useless even at log K≫b if M is enormous and K is only a constant times M/b. At b=√M optimal scaling simultaneously requires exp(Ω(b)) menu choices, Ω(M) bits and at least log* M minus a constant batches. All three can be met together. In the opposite regime b=M a single fixed panel suffices. The ln M term is essential.

## Lower bounds

Fix any protocol. Ties, private randomization and shared coins can all be sampled prior to observations, still independent of the hidden mark. Under the null all signs are fair. For each i the alternative differs only on its own observations, with likelihood factor 1+ρX and both one-step divergences at most ρ². The reverse divergence and Pinsker imply 0.8≤1/M+√(bTρ²/(2M)) by averaging over i. Forward divergence compared to null bounds mutual information for a uniform mark by Tρ². Fano gives the ln M term for large M, with small M covered by the first bound.

### Randomly thinning the final schedule

Take A≤M/128 with ln A≥8, r=ceil(ln A/ρ²). For candidate i pre-generate the first r signs on a private tape. Stop that tape at its first likelihood crossing of A or its end. Denote the resulting likelihood Z_i and the number of these signs actually inspected before or at this stop by N_i. N_i is the minimum of the stopped tape length and total actual probes of i. Under the null the Z_i are independent with mean one and at most 1.5A. The change of measure

    E_i N_i = E₀ N_i Z_i

is exact. Tilting the stopped tape suffices since signs after its stop cannot affect the count. The schedule itself can continue arbitrarily after the count has frozen.

Averaged over i, correct guesses without reaching the end of the stopped tape have probability ≤A/M under the corresponding alternatives, by changing measure on the actual transcript. If average probability of using r signs is at least 0.3 then Σ E_i N_i≥0.3Mr. Otherwise the mean probability of an observed crossing is at least 0.4. Each null crossing has probability ≤1/A. Data processing until that crossing, r probes or termination gives ρ² Σ E_i N_i≥M(0.4 ln A−ln 2). Thus Σ E_i N_i≥Mr/8 either way.

Pad to T trials if needed, ignoring padding observations. Take h=ceil(T/r) independent uniform trial indices with replacement. Let U be the union of their panels. Conditional on the schedule and tapes, i is in U with probability at least 1−exp(−N_i/r)≥N_i/(2r). Consequently

    M/16 ≤ E₀ Σ_{i∈U} Z_i ≤ 2bh + 2A H₀(U | shared coins and indices).

The last inequality follows by the exponential variational inequality. For a fixed set of size at most bh, use ln(1+x)≥x/2 for x in [0,1.5] and independence to bound the moment of exp(Σ Z_i/(2A)) by (1+1/A)^(bh). Under a product of the conditional marginals of tapes and set, this holds for the random set. The divergence of their true joint law from that product is at most the conditional entropy displayed. The conditioning excludes the private input tapes. See [Russo and Zou](https://proceedings.mlr.press/v51/russo16.html) on the information cost of selection. Fresh index sampling matters because the observations on which the controller based its decisions depend on full trial order.

Two bounds on this entropy apply simultaneously.

* The commands determine U given the seed and indices, so H≤B ln 2. Choose A=M/(128(B+1)). When ln A≥8 this forces bh=Ω(M).
* The set ignores order and repetitions beyond membership. Hence H≤ln binom(K+h−1,h)≤h ln(e(1+K/h)). Choose A=b/(128 log₂(2D)). The right side of the preceding expectation bound increases with h. At h=δ M/b it is at most M times 2δ + δ ln(e(1+D/δ))/(64 log₂(2D)). This is below M/16 for a sufficiently small absolute δ, uniformly in D≥1. Again bh=Ω(M).

In both cases r=O(T) by the ln M term, so the ceiling in h costs only a constant. If ln A<8 the corresponding penalty is bounded and covered by baseline exposure. This proves both restrictions without imposing a specific stopping strategy. Sol thin_panels checked the ceiling and suggested using pre-generated tapes. This proof also avoids the normalization slip corrected in F222 ERRATUM.md.

### Batches

The iterated logarithm for biased coin selection is established in [Agarwal, Agarwal, Assadi and Khanna](https://proceedings.mlr.press/v65/agarwal17c/agarwal17c.pdf). Here is a direct argument for this special input, tracking constants uniformly in depth. Put u=max(1,bTρ²/M), x₀=0 and x_j=10⁴(j+1)⁴ u exp(x_{j−1}), starting at j=1.

Consider under alternative i the first batch j whose cumulative number of probes of i exceeds x_j/ρ². This event is determined before batch j starts. Its probability averaged over i is at most

    √(exp(x_{j−1}) u/x_j) = 1/(100(j+1)²).

Under the null the average probability is at most u/x_j by the observation budget. On the event, the previous history has at most floor(x_{j−1}/ρ²) probes of i. Its likelihood there equals the likelihood stopped at that many probes, whose null second moment is at most exp(x_{j−1}) by normalizing the squared likelihood by 1+ρ² per observation. Apply Cauchy across histories and i. By the same argument, success without any exceedance is at most √(exp(x_R)/M) on average.

Let y₁=320000u and y_{j+1}=exp(y_j). Then y_j≥2x_j by induction since x_j≥ln(20000(j+2)⁴u). If ℓ_R(M)≥320000u then ln M≥y_R, so the last term is at most M^(−1/4). The tails sum below 0.01, a contradiction for such M. The baseline absorbs the floor on u. Sol batchrec224 supplied the uniform inversion argument. Luna depth_limit224 flagged the excluded M=1 case.

## A single construction

### Menu

Always provide a partition into ceil(M/b) panels. It lets us measure individual positions by ignoring all other outcomes. When L≤√b or b<2²⁴ we will need only this partition.

Otherwise take J=ceil(2 log₂ b). For each j=0,...,J put q=floor(L/(8(j+4))) and g=max(1,floor(M/(2^j q))). Partition into g nearly equal blocks by residue. Include the q-subsets of each block. Here q≥1, q≤b and q is within an absolute factor of L/(j+4), since √b≥16(J+4) for b≥2²⁴. Block sizes are between q and 3·2^j q, so each contributes at most (3e·2^j)^q≤2^(L/8) panels. There are at most M blocks per scale. The menu fits since

    2+(J+1)b·2^(L/8) ≤ 2^(L−1) ≤ D

by L>√b and the stated cutoff. The design needs no explicit enumeration of the subsets.

For any s surviving positions, a deterministic controller can cover them with

    O(1 + (s/L) ln(eM/s) + min(s,M/b²))

panels. While v positions remain and v≥M/b² take j=ceil(log₂(M/v)). Since gq≤v whenever g was obtained by flooring a number ≥1, some block has q survivors except possibly in the one-block case with v<q. Then include the v survivors and fill arbitrarily. Otherwise take any q survivors in such a block. Ignore filler outcomes and remove the positions just served. Except for one final partial panel, charge each selected position O(ln(eM/v)/L), which sums to the middle term by the factorial bound. Once v<M/b² use individual positions from the base partition. This last provision permits M arbitrarily larger than b².

### Schedule and bits

Put t=ln M and define

    z₀ = 2 + max{ℓ_R(M), ln(b/L), ln(M/(B+1))},
    z_{j+1}=exp(z_j).

At stage j from zero with s positions retain v=max(1,floor(M exp(−3z_j))) by largest fresh means. End immediately at v=1, which happens within R stages since z_{R−1}≥t. Each nonterminal step decreases s strictly. Measurements take a common number q of repetitions per panel rounded up from

    (8/ρ²) ln(8(j+1)(j+2)(1+s/v)).

Use one chosen measurement per position per repetition. As in F223, threshold ρ/2, Hoeffding and Markov give error at most 1/(8(j+1)(j+2)). Thus overall success is at least 7/8. We have q=O(ρ⁻² min(z_j,t)) since s/v≤min(M,2 exp(3z_j)), and at every executed stage j≥1 the prior z was below t/3. No knowledge of the mark is required.

Send only nonterminal survivor ranks. The bit total is at most the sum over these j of

    1 + v log₂(eM/v) ≤ M exp(−3z_j) [1 + (1+3z_j)/ln 2].

Use monotonicity of v ln(eM/v) and M exp(−3z_j)≥2. For z≥3 the expression in brackets is ≤exp(2z)/4. As z grows at least by one each time, the total is below M exp(−z₀)/2≤(B+1)/(2e²). Since the number of bits is integer this fits even B=0. Controller and executor agree on all parameters and ordering. The final selection stays private. The construction presumes a shared precomputed schedule of sizes and repetitions, so real arithmetic comparisons need not travel over the channel.

### Time

The first scan costs O(ρ⁻² (M/b) z₀). For each later stage write x=z_{j−1}, so s≤M exp(−3x) and ρ² q=O(min(exp(x),t)). Summing the one-panel overhead over stages costs O(t) in scaled units since z grows at least geometrically before the last stage. The middle coverage term costs at most a constant times

    (M/b) (b/L) exp(−2x)(1+3x),

summable to O(M/b) because x≥ln(b/L). The residual min(s,M/b²) costs O((M/b) exp(−x/2)) using the geometric mean. When using only the partition, charge one panel per survivor, giving O((M/b) b exp(−2x)) for each later stage. For L≤√b we have 2z₀≥ln b, and for b<2²⁴ the width is bounded absolutely. These series cost O(M/b). This proves simultaneous attainability without a multiplicative loss for rounds or a hidden dependence on M/b in the size of the menu.

## Evidence and scope

Python 3.13 -B thin.py enumerates two adaptive designs and every thinning sequence for six trials. It verifies the actual stopped likelihood identity and both sides of the retention inequality, using terminal stopped values as in F222. Full tapes in the proof offer an alternative representation. scales.py checks a continuous cost envelope reaching ln M=10^100, plus small integer schedules. The envelope is a numerical diagnostic with selected constants. packets.py covers larger nonempty packets and checks residue grouping on every subset of sizes 13, 15 and 14 using scaled quanta. Very large integer scenarios use approximate floating cuts and a conservative bit bound. Counts 303104+160630+57728 guarded structural cases, excluding local loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest dfd0683cf9cc2d9e3de76025f5d047bfbc66ddf6fe36947c3552223534154b78.

The trial count prices an idealized evidence source. No return-bandwidth, software runtime, absolute priority or real-world throughput claim. Next ask which independence assumptions are indispensable to menu and command bounds. In particular orthogonal signs can have higher-order constraints.
