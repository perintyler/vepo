# How much independent evidence survives reuse of random inputs?

There is a known finite hypergraph. Vertices are independent latent random inputs. A trial i is an arbitrary binary function of the inputs in its hyperedge S_i. Include a private input for each trial. The observer sees the flags X_i, with 1 denoting an adverse outcome. Under the null each flag has probability q. Under the alternative each has probability at least p>q. Dependence is otherwise unrestricted within this model under both hypotheses. Let e* be the minimum, over randomized tests, of the maximum of both worst errors.

Write M for the fractional matching number,

    M = max Σ_i w_i,      w≥0, Σ_{i:v in S_i} w_i ≤ 1 for each v
      = min Σ_v b_v,      b≥0, Σ_{v in S_i} b_v ≥ 1 for each i.

The second equality is finite LP duality. Assume at least one trial and p<1.

**Results.**

1. At q=0, e*=s/(1+s), s=(1−p)^M, exactly.
2. For 0≤q<p≤1/2 the information scale at fixed risk is M(p−q)²/p, up to universal constants. As p→0 with this scale diverging, −ln e* is asymptotic to M times the Bernoulli Chernoff information for q versus p. Hypergraph sizes and degrees are unrestricted.
3. At bounded positive information scale and p→0, if the hypergraph is a union of independent components with uniformly bounded numbers of trials, even the limiting risk is the same as for M independent trials, up to rounding. Components need not have identical laws.

These also hold if X_i reports an all-failure panel of n bits, the observer sees every bit, and each panel is locally uniform under the null with q=2^−n. For this extension the alternative has only the panel failure constraint, as in F134. Given the flags, fill each nonempty panel with an independent uniform nonzero word under both constructed hypotheses. No other information is gained on this hard instance.

## Fractional matching test and fractional cover adversary

Use optimal weights and W=Σ w_i X_i. The fractional form of Hölder's inequality gives

    E exp(tW) ≤ Π (E exp(t X_i))^w_i.

Integrate one independent source at a time, using exponents 1/w_i for incident factors and adding a constant factor for slack. See [Wang et al., Learning from Networked Examples](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf), in particular Lemma 4 and Remark 8, and the [read-k bound of Gavinsky et al.](https://arxiv.org/abs/1205.1478). In particular Var(W)≤Σ w_i Var(X_i) by comparing second derivatives at zero. We may assume alternative probabilities equal p for upper bounds on missed detection by increasing tests, by independently thinning excess flags. In the other direction, take an optimal cover b. Give each source a line segment of length b_v with an independent homogeneous Poisson process. Inside its allowed segments each trial fixes portions of total length exactly one. Distinct trials may overlap. The union of used portions has full length M, since the used lengths themselves cover every edge. Flag when the trial's portions contain any point.

Under probabilities x=q,p choose rates h(x)=−ln(1−x). One may equally use independent uniform latent seeds with hypothesis-dependent maps. The flag probabilities are exact. Observing the entire process is at least as informative as observing the flags. Given total count the locations are uniform under either positive rate, with the empty case immediate. Hence a lower bound on e* is the randomized minimax error for

    Poisson(M h(q)) versus Poisson(M h(p)).

Compare the common shocks of [Marshall and Olkin](https://www.tandfonline.com/doi/abs/10.1080/01621459.1967.10482885). Sol shared_test independently obtained both sides of this construction and the exact zero-null result.

At q=0 reject on any flag. The chance of no flag under the alternative is at most (1−p)^M by the same Hölder inequality, and this is attained by the cover construction. Randomize rejection with probability s/(1+s) on the empty observation to equalize errors, proving claim 1.

## Information and reliability

Threshold W/M between q and p. The exponential moment inequality yields the usual Bernoulli Chernoff bounds with sample count M. Choosing the threshold x where D(x‖q)=D(x‖p), using binary relative entropy, gives exponent M C_B with C_B the common value. This is Bernoulli Chernoff information by direct substitution. At q=0 take C_B=h(p). It is at least (√p−√q)²/2 by using the affinity at power 1/2. The Poisson pair's affinity is exp(−M(√h(p)−√h(q))²/2) by summing its series. At p≤1/2 the squared difference is O((p−q)²/p), proving claim 2 at fixed risk via total variation.

For the sharp exponent pass to subsequences with q/p→r. Put a=h(q), b=h(p). The Poisson Chernoff rate per unit M is

    C_P=z ln(z/b)−z+b,        z=(b−a)/ln(b/a)

for positive a, and b for a=0. For 0<r<1, both C_B/p and C_P/p converge to y ln y−y+1 with y=(1−r)/ln(1/r). Indeed the Bernoulli crossing x=(b−a)/[ln(p/q)+b−a] and z both divided by p tend to y. For r=0 use x/p→0, giving C_B~p. Even the empty count alone under the hard pair gives error at least exp(−Mb)/2. For r=1 both rates are asymptotic to (p−q)²/(8p), by Taylor expansion about p and b respectively. Here the crossing x is the mean over [q,p] weighted by 1/[u(1−u)], and z the mean over [a,b] weighted by 1/u, so each is at its midpoint to relative o(1) in the gap.

When r>0 change measure to Poisson(Mz). Both log densities relative to that measure have mean −M C_P and variance O(M C_P), since they are affine in the count with slopes ln(a/z),ln(b/z). Thus on an event of probability tending to one both densities exceed exp(−(1+o(1))M C_P) by Chebyshev. Integrating their minimum and dividing by two proves the converse for diverging information.

## Fixed risk with bounded components

Consider components of at most d trials each, fixed d, on disjoint source sets. Suppose p→0, q/p→r, M(p−q)²/p→c∈(0,∞). The Poisson comparison implies the lower risk described below. For an upper bound use optimal fractional matching weights on each component. By thinning we need exact probabilities only, x=q or x=p.

For r<1, independently report one signal per component g with probability min(1,W_g) given its weighted sum W_g. This is an increasing randomized transformation. If W_g>1, the union bound over subsets of flags whose weights sum above one gives

    Pr(W_g>1) ≤ 2^d x^(1+η_d)

for some fixed η_d>0. Indeed no such subset has a common source. A subset of size h with no common source admits weights 1/(h−1) each, so all its flags occur with probability at most x^(h/(h−1)) by Hölder. For d≥2 use η_d=1/(d−1), with singleton components immediate. The signal probability therefore differs from M_g x by at most d 2^d x^(1+η_d). Each M_g≥1. Summing gives mean M x+o(1), with largest individual probability at most d p. By [Poisson approximation](https://msp.org/pjm/1960/10-4/pjm-v10-n4-p11-p.pdf) the signal count converges uniformly in nuisance laws in total variation to Poisson means r t and t respectively, with t=c/(1−r)². An increasing randomized likelihood threshold attains the limiting minimax error for this pair, the same pair as in the lower bound.

For r=1 use W directly, with midpoint threshold M(q+p)/2. Its variance on each side is at most M p by the moment inequality. Along any subsequence where the variance divided by M p tends to a positive number, independent bounded components give a normal limit by the central limit theorem since M p→∞. A vanishing variance ratio gives zero limiting error by Chebyshev. Thus the worst limiting error is at most Φ(−√c/2). The two Poisson means of the converse have separation asymptotic to √c standard deviations. Their equal-prior likelihood threshold is at the midpoint to o(1) standard deviations, so the same lower bound follows as in F133. This proves claim 3.

## Pairwise overlap loses information

Take seven trials with three nonprivate inputs each. In one design every trial sees the same input plus two inputs used only by it. In another take the seven translates of {0,1,3} modulo seven. Every pair of trials shares exactly one input in either design. There is no disjoint pair. The first M is one, the second is 7/3 by constant weights 1/3 on both sides of the LP. Private noise is permitted in both. The exact chance of avoiding all adverse flags in the worst case is (1−p) and (1−p)^(7/3), respectively. This comparison describes evidence of adverse events. It does not say shared source text itself is a random variable.

Python 3.13.12, python3.13 -B check.py. Enumerated all 128 patterns of source activations for five probabilities p=1−(1−1/d)³, verifying the marginal sum and the exact avoidance probability and computing the clipped signal. Its ratio to 7p/3 increases to 0.9961 by d=512. Charged 16000 of 180000. Costs of inference unknown. Manifest af7005373c41383389e6ab8b59ba4f6302198bdd151cddbbaf27b2a0b4154cd9. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The weighted concentration bound is prior work. The additional results here compare it to a matching adverse experiment under the prescribed incidence structure and prove a limiting decision-theoretic statement. Does the fixed-risk result survive large connected components, or can one construct a different limiting experiment?

