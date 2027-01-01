# Capacity when the verifier cannot afford every trial

Let each binary flag be a function of prescribed independent inputs and private noise. Each flag has probability at least p, with 0<p<1. One may inspect at most B≥1 chosen flags, sequentially if desired, seeking one actual flag. Let M denote the fractional matching number of trials against inputs as in F135. The verifier knows the incidences, draws private randomness after the adversary fixes the laws, and must minimize worst miss probability. Write U(M,B,p) for the supremum over finite incidence structures of value M of this optimal miss probability.

**Theorem.** For integer M define

    A = E (1−J/M)^B,    J~Bin(M,p),
    I = min_{0≤s<1} [D(s‖p)−(B/M) ln(1−s)],

where D is Bernoulli relative entropy. Then

    A ≤ U ≤ exp(−M I).

Write x for the minimizer and t=B/[M(1−x)]. The two bounds differ by a factor tending to one uniformly as p→0. More precisely A/exp(−M I) ≥ 1−4tx, with tx≤p/[e(1−p)]. For fixed p and B/M→β∈(0,∞), the ratio tends to 1/√(1+t₀x₀), using limiting parameters. This proves the sharp exponential rate while leaving the finite extremum open. At B=1 or B=2 the lower bound is exact.

## A private schedule

Under any fixed verifier seed, the query list before seeing any flag is exactly its list on the all-zero transcript. One may commit to that list without increasing misses. Draw B independent indices in proportion to optimal fractional matching weights w_i, caching repeats. Write S=Σ w_i X_i/M. The conditional miss probability is (1−S)^B.

For t≥0 the fractional exponential moment inequality from [Wang et al.](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) gives

    E exp(−tMS) ≤ (1−p+p exp(−t))^M.

The displayed objective is strictly convex with interior optimum characterized by

    x=p exp(−t)/(1−p+p exp(−t)).

Using the upper tangent to ln(1−S) at x, the expected miss is bounded by

    (1−x)^B exp(tMx) (1−p+p exp(−t))^M = exp(−MI).

This part holds also for noninteger M. For B=1 use the mean directly. For B=2 thin down to exact marginals p, which can only increase misses. The same exponential bound has equality at zero with matching first derivatives, hence Var(S)≤p(1−p)/M. Thus the quadratic expectation is bounded by A.

## A hidden assignment

Take Mh trials and one independent input usable by each possible h-subset, with private noise also allowed. Equal weights 1/h give M, and any partition into M h-sets gives the matching fractional cover. In a prior over adversaries, choose a uniform balanced partition and copy one independent Bernoulli(p) input per part to all its users. These are legal fixed laws individually. Even an adaptive verifier on its all-zero transcript cannot select more than B distinct trial labels. By symmetry the probability that B distinct choices miss, for Mh≥B, is

    E [ binom((M−J)h,B) / binom(Mh,B) ].

Fewer distinct choices cannot improve it. This lower bounds the minimax value for that instance since some fixed law gives at least the prior mean. Letting h→∞ at fixed M,B,p gives A. Sol probe_cost independently found the balanced construction and the variational rate by a tail partition argument.

In the same instance for h≥B a deterministic policy has optimal worst miss 1−p: its list can be placed in one common part by the adversary. This yields an unbounded gap in detection exponents as M and B grow at comparable rates. Publicly revealing the random list before the maps are fixed would lose the guarantee.

## Tightness of the tangent

Exponential tilting by exp(−tJ) sends Bin(M,p) to Bin(M,x). Dividing by the tangent bound gives

    A exp(MI) = E_x [(1−Z)^B exp(BZ)],     Z=(J/M−x)/(1−x).

For z≤1 the integrand lies in [0,1]. Its deficit from one is at most 4B z². Indeed for |z|≤1/2 use −ln(1−z)−z≤2 z², otherwise the assertion is trivial. Since B E_x Z²=tx the stated uniform bound follows. Also tx≤p t exp(−t)/(1−p). With p fixed and B/M tending to a finite positive β, B Z² tends in law to t₀x₀ times a squared standard normal and B|Z|³→0 in probability. Boundedness gives the stated limiting ratio by Gaussian integration.

For any M and B, replacing (1−S)^B by exp(−BS) gives a simpler upper bound on miss of [1−p(1−exp(−B/M))]^M. At p→0, M→∞ and B/M→β∈(0,∞), the exponent is asymptotic to Mp(1−exp(−β)), by the tilt equations and the relative bound above. Thus one inspection per effective trial retains fraction 1−1/e of the all-trials exponent in the worst case in this regime. The number resembles the [correlation gap for submodular returns](https://web.stanford.edu/~yyye/priceofcorrelation.pdf). Here it arises from a hidden assignment and the probability of completely missing, under a prescribed independent-source representation.

## Evidence and scope

Python 3.13.12, python3.13 -B check.py. Exact rational balanced and binomial expectations at M=2,5,16,64 and B=1,M,3M for p=1/2,1/16,1/256, with h=64. Numerical bisection checks the tangent and ratio bound. For M=B=64, p=1/256, the prior lower bound was about 0.852369, its h→∞ limit 0.852982 and the tangent upper 0.853601. Charged 43560 of 210000. Inference costs unknown. Manifest a9602e987f33763238db055d4691d36a743f1db644ec4b087dbaa145c2cbfb08. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

The exact finite upper target A would follow from domination of every positive integer moment of the weighted sum of unflagged trials by the corresponding binomial moment. Does the source model imply this stronger statement? Exponential moment ordering alone does not justify coefficientwise comparison.

