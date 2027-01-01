# The price of one fewer feedback wave at every fixed depth

For a finite distribution of states, a finite menu of deterministic binary tests and at most k tests on every path, let B_j be the maximum entropy in bits of the transcript in at most j simultaneous batches with feedback between batches. Tests and the distribution can vary with k. No restriction on computing an optimal policy. Random selection with the coins known to the planner cannot improve this quantity. For every fixed integer r≥2, among instances with B_r>0,

    inf k B_(r−1) / B_r = T_r(k) + O_r(1),
    T_r(k) = (r−1) log k + (r−2) log log k.

All logs are base two. Constants can depend on r. The result makes no uniform claim as r grows. F82 gives the sharper constant at r=2. F83 gives the first case requiring early work across multiple alternative branches.

## Lower construction for the advantage of the extra wave

For r≥3 write L=log k, m=ceil(k L), b=ceil(k/L). There are r−1 independent uniform labels. The first r−2 have m values each, the last k. Use ordinary bits for the first. For each later label provide b tests per possible earlier prefix, gated to zero outside that prefix. Use one distinct weight-two word per label value by taking successive cyclic distances on b positions, all translates at a distance before starting the next. There are enough distances below the antipodal one for large k since b²/m grows. Maximum occupancy per position on a label with n values is at most 2 ceil(n/b), hence frequency O(1/b) for either n. The remaining k−ceil(log m)−(r−2)b independent fair payload bits can each be read through a test addressed to an entire tuple of labels, zero elsewhere. Reading successive labels then payload gives B_r≥k−O_r(k/L).

For any r−1-wave strategy simulate a second run that in wave j forces all responses for label i>j to zero and forces all payload responses to zero before the final wave. Its history entering wave j depends only on labels before j. Before the final wave a premature label test would have to guess label j and hit a positive position in a later independent label. Its conditional probability of differing is O(1/(mb)). A payload test would have to guess both label j and the last label, with probability at most 1/(mk). The expected number of premature positive label tests or active early payload gates on this modified run is O(1/k). This also bounds the probability of any divergence before the final wave by considering the first difference. In the last wave the modified run has at most one active payload query in expectation since the last label is independent of its history. Returning to the original run costs at most k additional active payload tests on a divergence. Conditional on all labels, the entropy chain rule charges at most one bit per active payload test. Thus B_(r−1)≤(r−2) log m+log k+O_r(1). This gives the claimed upper bound on the infimum.

## Converse with a budget reserve

Consider any r-wave policy P of entropy A and cap k. Charge each bit of conditional entropy by the cumulative number of tests spent through its wave, excluding the final wave from the cost. Normalize the sum of these expected charges by kA to get e∈[0,1]. In one wave e=0. Zero entropy or zero budget has e=0. For r≥2 let a be first batch size, K=k−a, H the entropy of first replies with probabilities p_i and conditional continuation policies of entropies A_i and fractions e_i. Then

    A=H+Σ p_i A_i,       k A e=a A + K Σ p_i A_i e_i.

We prove two simultaneous statements by induction on r. Positive constants can depend on r, and in the second statement on a fixed 0<θ≤1. Bounds are asymptotic and may be made vacuous for small budgets by increasing their constant remainders.

* With r−1 waves and budget k one can extract at least (A/k)[T_r(k)+c e log k−O(1)].
* With r−1 waves and budget floor(θk) one can extract at least (A/k)[T_r(k)−C e log k−O(1)].

A useful observation without wave compression is that if e≤u/2 for fixed u>0, stopping before any early wave that would exceed uk loses at most half the conditional entropy by the charge definition. On paths that survive, retaining a fraction u of the last wave retains that fraction of its expected entropy by averaging subsets. The chain rule in a fixed order proves this by conditioning on fewer earlier variables. For sufficiently large k one can instead retain fraction u/2 using floor(uk) slots. Thus at most 2uk tests suffice for a positive constant fraction of A in the original wave count.

### Base case r=2

Now e=a/k. At full budget, taking the first batch and one fixed continuation gives at least H+max p_i A_i. Write R=Σp_i A_i/K, q_i=p_i A_i/(KR) when defined. Since p_i≥R q_i, H≥R H(q). Thus the value is at least R[log(1/max q_i)+K max q_i]≥R[log K−O(1)], as well as H. This gives at least (A/K)[log K−O(1)] by A=H+KR. When K≥k/2, multiplying by k/K≥1+a/k gives the positive bonus. When K<k/2, the increasing function K/(log K−O(1)) for large K gives an even stronger guarantee by comparison with k/2. Bounded K gives a bounded ratio as in F82. At reduced budget the claim is vacuous if a>θk/2 by making C large. Otherwise retain all first tests and a constant fraction of a fixed continuation, replacing K max q_i by a constant times K max q_i in the same bound.

### Inductive step, compressing the continuation

Let r≥3. First keep the initial a tests. We derive bounds at the remaining scale K with a budget of either K or floor(θK) extra tests, each including whatever tests are run alongside those a. Assume R>0 and K large. Use R and q as in the base case and set L=log K, μ=Σ q_i e_i. The first replies give H≥R H(q).

Fix a small constant τ>0, for example θ/32 (use θ=1 for the full case). Among branches with e_i≤τ let M be the maximum q-mass with sum of e_i at most τ. Include the first batches of these selected continuations alongside the original first batch. Each costs at most K e_i on branches of positive entropy. Charge all selected work on every path, at most τK. If a selected branch occurs, the observation above with u=2τ permits retaining a fixed positive fraction of its entropy. Its first continuation batch was already read and its remaining waves fit in r−2 waves. On unselected branches the reduced-budget induction with fraction θ/2 applies. Each policy fits the remaining budget for large K. Any duplicated queries can be reused. Conditioning on the original first answers gives additive contributions, since the recorded transcript contains the replies needed by the chosen continuation even if some were read early.

Writing V for the best value at this budget and wave count gives

    V/R ≥ H/R + T_(r−1)(K) − C₁ μ L + c₁ K M − O(1).

Indeed selected branches supply a constant times K per unit q-mass, more than enough to also cover their O(L) baseline. At full budget we have a second option. Without any early work, apply full-budget induction on each branch. This yields V/R≥H/R+T_(r−1)(K)+c₂ μL−O(1). Taking a fixed small positive weight on the first bound and the remainder on the second preserves a positive coefficient on μL and a positive coefficient on KM. The maximum is at least that weighted average.

### Paying for the distribution of branches

In either case we may assume V/R≤(2r+4)L, which implies M=O(L/K) by the first inequality. If larger, the desired remaining-scale bounds follow immediately with small bonus constant. At full budget, starting any one continuation's first stage alongside the initial batch and completing that branch yields V/R≥K max q_i. At reduced budget we have no such global guarantee.

Set M'=max(M,1/K). Among eligible branches with e_i≤τ the exceptional ones with q_i>(2/τ)M'e_i together have q-mass at most M. Otherwise they cannot all fit. If their total size exceeds τ there is a subset with size in (τ/2,τ] by selecting one large item or accumulating small ones. Its mass exceeds M, a contradiction. The remaining eligible branches with positive mass satisfy, for every fixed γ>0,

    −log q_i + γ L e_i ≥ log(1/M') + log L − O(1),

by minimizing −log e_i+γ L e_i. At full budget this inequality also holds for ineligible branches by max q_i=O(L/K) and e_i>τ. At reduced budget we can drop ineligible branches here at a cost at most O(μ L), since their mass is at most μ/τ. The exceptional mass costs O(ML)=o(1). Thus in the full case spend only half the positive coefficient on μ L as γ. In the reduced case absorb this cost in the existing penalty. Finally log(1/M') plus any fixed positive multiple of KM is at least L−O(1). Using H/R≥H(q) pays the extra L+log L to reach T_r(K).

We have proved V/R≥T_r(K)+c₃μ L−O(1) with full budget, and V/R≥T_r(K)−C₃μ L−O(1) with the indicated reduced continuation budget. This proof counts actual eligible mass, as required by Sol depth_converse.

### Returning to k

In both cases V≥H, so a bound V/R≥J=O(L) also implies V≥(A/K)(J−O(L²/K)) by A=H+KR. At full budget, if K≥k/2 then T_r(K)≥T_r(k)−O_r(1), k/K≥1+a/k and e≤a/k+μ. This gives the required positive bonus. If K<k/2, omitting the bonus at scale K and using eventual monotonicity of K/(T_r(K)−O(1)) suffices as in the base case. For bounded K, keep first replies and take a fixed continuation chosen for each branch. The bounded-depth F81 ratio or the finite tree node count gives a bounded loss. If R=0 the first answers give all entropy.

For a reduced total budget floor(θk), the claim is vacuous when a>θk/2. Otherwise use the reduced continuation result with fraction θ/2. Now K≥k/2. If H>A/2 the retained first answers suffice. Else the recurrence gives e≥μ/4, so the remaining-scale penalty is absorbed in O(e log k). This closes the two inductions.

## Evidence and scope

[Canonne and Gur](https://arxiv.org/pdf/1702.05678) establish a hierarchy for property testing. Here the task measures entropy under a known prior and gives a common-instance ratio for every fixed adjacent pair of wave counts. [Yang, Dang and Fischer](https://eecs.wsu.edu/~zdang/papers/entropygain.pdf) study entropy in test trees. This report concerns unconstrained menus and possibly very large hidden state spaces. No priority or practical speedup claim.

Sol depth_witness independently gave the modified-run coupling including early gated zeroes. Sol depth_converse checked additivity and flagged the eligible-tail issue addressed above. Python 3.13.12, seed 84, python3.13 -B verify.py. Checked 180 random policy trees for the charge identity and truncation inequality. Audited cyclic degrees on six symbolic scales. Compared modified and actual paths over all 256 label tuples and two shared payload-bit values for twelve toy strategies with four source stages and three competing waves. There were 220 divergent paths. This deliberately small coupling test uses shared payload values and does not demonstrate the entropy rate. Charged 23023 structural units under 125000 plus unused 60000 reserve. Manifest 3f8e06cd797b427d8b3af1cd5b3dd2f1a83359f944cbecb7b7dda0c765c29099. No timing, source change or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How do these comparisons change with an explicit finite inventory of jobs or a realistic state prior?
