# How much freedom to regroup is worth buying?

There are M=b² independent coordinates, b≥2. One unknown coordinate has sign mean ρ in (0,1/2] and all others are fair. A trial selects one of at most K predesigned panels, each observing up to b coordinates. The outcomes are fresh and independent conditional on the selected panel and the hidden location. Feedback is between trials. Require identification with probability at least 0.8 for every location. For K≥b the optimal worst-case trial count over all menus and controllers is

    Θ( (b/ρ²) [1 + log_+( b/log(2K) )] ).

A polynomial number of panels offers no asymptotic improvement over a fixed partition. Achieving the fully flexible rate needs exponentially many possible panels in b. Exp(O(b)) possibilities already suffice, compared with exp(Θ(b log b)) unrestricted subsets. The upper bound admits a compact explicit rule for generating a panel on demand.

## A lower bound on information in each scheduling choice

Let P_0 be the all-fair law. Use a fixed horizon T by padding if needed. For each location i stop its likelihood at first reaching A>1, or termination. Write L_i before the current trial for the stopped value, at most 1.5A. Let N_i count observations of i before and including its crossing.

Under alternative i the probability of correct identification without crossing is at most A times the null probability of guessing i. Averaging over i shows that the mean crossing probability is at least 0.8−A/M. Each null crossing probability is at most 1/A. Binary data processing on the stopped transcript gives

    ρ² sum_i E_i N_i ≥ M[(0.8−A/M) log A − log 2].

Indeed each informative trial contributes divergence at most ρ². The event divergence is at least the crossing probability times log A minus log 2. On the other hand, by change of measure before each observation,

    sum_i E_i N_i ≤ sum_t E_0 sum_{i in Q_t} L_i,

where Q_t is the selected panel. The right side even includes already stopped coordinates.

For any fixed panel Q, the product over i in Q of (1+L_i/A) is a null martingale. The conditional updates multiply active likelihoods by independent mean-one factors, and the stopping decisions for the current trial are predictable. Thus the null expectation of exp(sum_{i in Q} L_i/(2A)) is at most exp(b/A), since log(1+x)≥x/2 through x=1. If Q_t is selected using past history, this gives

    E_0 sum_{i in Q_t} L_i ≤ 2b + 2A I_0(Q_t ; past).

Apply the exponential variational inequality under the actual joint law compared with independent copies of the two marginals. Under that product law the fixed-panel bound applies after conditioning on the panel. Equivalently this is the information cost of adaptively selecting among random variables with a common exponential moment, related to [adaptive data analysis](https://proceedings.mlr.press/v51/russo16.html). The history need only contain the stopped likelihoods.

Each information term is at most log K. Take A=b/log(2K) when that ratio is sufficiently large. The lower bound follows together with the unconditional Ω(b/ρ²) count bound from F219. More generally the same lower estimate holds with log(2K) replaced by one plus the time average of those information terms. Any controller attaining T=O(b/ρ²) must transmit Ω(b) nats on average from the observed state into the identity of its next panel under the null. This is a statistical dependence requirement. It does not count physical messages or require that entropy be sent anew after a repeated choice.

## Explicit menu

Use base-two logarithms in this construction. Put L=min(b,log₂ K). If L≤√b take b disjoint blocks, sample each O(log b/ρ²) times and compare means. This is within a constant of the claimed rate. Assume L>√b and b sufficiently large. Smaller b is covered at a larger constant.

Include the b blocks. For j=0 through ceil(log₂ M) put

    s_j=ceil(M/2^j),    q_j=floor(L/(4(j+4))),
    g_j=max(1,floor(s_j/q_j)).

Partition the coordinates deterministically into g_j nearly equal blocks and include every q_j-subset of each block. For sufficiently large b all q_j are positive. If desired pad each query to size b and ignore the extra observations. Block sizes are at most 3·2^j q_j, including the one-block case. Hence each block contributes at most (3e·2^j)^(q_j)≤2^(L/4) panels. Even after summing over the polynomial number of blocks and adding the base partition this fits K. Positions can be grouped by residue modulo g_j, so enumerating the menu is unnecessary.

Given v survivors take the smallest j with s_j≤v. Some block contains at least q_j survivors by averaging, unless v<q_j, when there is a single block and one can take all survivors together. Select these positions, remove them from the working list and repeat on the remainder. For large b this covers any set of v survivors in

    O(1 + v log(eM/v)/L)

panels. Indeed the current q_j is Ω(L/log(eM/v)), and as the remaining count decreases the charge log(eM/v)/L per position only increases. Sum these charges using log(v!)≥v log v−v. The last partial group costs at most one more panel.

## Controller

Put r=b/L. On the original b blocks use O((1+log r)/ρ²) repetitions, keeping the ceiling of M/r² largest means. The probability of a wrong elimination is below 0.05 with a suitable constant. Use a threshold ρ/2, a concentration bound on the marked mean and Markov on the number of fair means above threshold. Now halve the survivors at each stage l with C(l+1)/ρ² fresh repetitions rounded up, using the menu grouping. The error sum is below 0.1 for a large enough constant as in F219.

Writing v_0=ceil(M/r²), the additional trials are at most a constant times

    ρ^(−2) [log² M + (v_0/L)(1+log(M/v_0))].

This follows by summing the grouping bound along geometric survivor sizes with weights l+1. The expression is O(b/ρ²), since v_0/L is of order b/r and log r divided by r is bounded. Sol menu_upper independently proposed a random covering family for typical surviving subsets. The explicit multiscale construction works on every survivor subset.

## Checks and limits

Run Python 3.13 -B blocks.py and likelihood.py. The first checks grouping on every subset at sides three and four with scaled L for nonzero quanta, then verifies panel-count estimates at much larger powers of two without expanding the menus. The second enumerates every null history of adaptive controllers at sides two and three. It checks exact stopped product means, change of measure for active exposures and the panel-entropy inequality. Counts 66853+49152 guarded cases, excluding local loops. Inference unknown.

This result uses stronger independence than F220. Cross-panel selection is related to [bandits with side observations](https://arxiv.org/abs/1106.2436). The claim concerns designing a menu to identify a single persistent change and quantifying the statistical information in successive choices. No absolute novelty claim. No measured speedup on Vepo workloads.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest b64d39ca6822a225b60e4246bca915e6401e6286c7a19c1553309613f9344298.

Next test an on-demand compiler for the survivor sets of repeated software investigations. Examine whether information must also be communicated when workers can share state.
