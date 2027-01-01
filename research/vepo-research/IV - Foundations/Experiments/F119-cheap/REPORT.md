# When many waves make sharing unnecessary

Use the F118 model. A wave starts from one certified state. Independent arcs of length d cost d and survive with probability exp(−d). Every named check costs τ>0. Preplan a finite forest. A check hits when its path survives. Only the deepest verified success is needed for progress D, taken as zero if no hit. A new wave can start from that point, with fresh independent extensions. Unresolved work is discarded. The hard cost bound over m waves is mc.

## Simultaneous exponential-moment comparison

**Theorem.** Order the checks in a forest by increasing depth, with arbitrary consistent tie breaking. Let l_i be the incremental length of path i outside the union of preceding paths. Run a sequence of independent single paths of those lengths, one endpoint check per path, adding certified advances. Let D′ be their sum. Costs agree after unused arcs are pruned. Then

    E exp(s D′) ≥ E exp(s D)   for every s>0,
    E exp(s D′) ≤ E exp(s D)   for every s<0.

In addition, E D′ bounds the expected length of the union of all successful paths in the original forest. The price of this comparison is additional opportunities to use feedback. It preserves the total work and number of checks.

Resolve into binary forks with zero-length arcs if needed, treating internal checks as zero-length tips. At a fork below a common stem of length d, keep the stem on child one with shortest check length l measured from the fork. Run child two separately from ground. Write p=exp(−d), u=exp(sd), M_i=E exp(sD_i) for the two child moments given a sound fork, and q_i for probabilities of no hit. Denote the moment of the maximum of the independent child outcomes by M. The shared moment is

    1−p+p[u M+(1−u)q₁q₂],

where the no-hit correction also allows a hit at relative depth zero. The replacement moment is

    (1−p+p[u M₁+(1−u)q₁]) M₂.

For s≤1, s≠0, use the comparison of M with M₁ M₂ from maximum versus sum. After multiplying the replacement-minus-shared difference by the sign of s this leaves the sufficient inequality

    (exp(d)−1)(M₂−1)/s ≥ ((u−1)/s) q₁(M₂−q₂).

Indeed on a child-two hit of length y≥l,

    (1−exp(−sy))/s ≥ 1−exp(−y) ≥ q₁,

since the shortest check in child one succeeds with probability exp(−l). Also (u−1)/s≤exp(d)−1. These follow by the integral of the exponential. Multiply the first bound by exp(sy) and average on hits.

For s≥1 use M−q₁q₂≤(M₁−q₁)M₂. To verify this, condition on a hit of child two at y. On a child-one hit of length x≥l, the difference exp(sx)−exp(s(x−y)_+) is at least exp(sl)−1. Its contribution on child-one hits is at least (1−q₁)(exp(sl)−1)≥q₁. This compensates for all child-one misses after factoring exp(sy) out of the maximum moment. On a child-two miss, exclusion of simultaneous misses gives equality. Substitution in the moment formulas proves the comparison, as M₂≥1 and M₂≥q₂.

For the union-length statement write S₂ for child two's expected covered length. The gain in expected covered length from the replacement is (1−p)S₂−p d q₁(1−q₂)≥0 since S₂≥l(1−q₂), q₁≤l and exp(d)−1≥d. Recurse on both resulting independent actions. This assigns each arc to its earliest descendant in the original order, giving exactly the claimed incremental lengths. Independent additions multiply moments. Sol all_tilts audited both signs directly by conditioning.

There is no stochastic dominance. With one tick equal to ln 4, a stem and two child arcs each of one tick give probability 7/64 of reaching two ticks. Independent advances of lengths two and one achieve that threshold with probability 1/16, smaller despite the moment comparisons. At threshold one the ordering reverses. This is also why the theorem does not solve every finite target by serial inspection.

## Consequences for long-run speed

A single path of length l yields mean l exp(−l) at cost l+τ. Let a∈(0,1) solve τ=a²/(1−a). By differentiation the best mean per cost is

    ρ=(1−a)exp(−a),

at l=a. Thus the maximum speed R(c) in F118 is exactly cρ for 0<c≤a+τ, attained in the rate limit by mixing that path with idle. The same upper bound cρ holds for all budgets, even for expected covered length. Sol path_challenge independently derived the path optimizer and noted the difficulty with a direct union bound double-counting shared length.

For any 0<c≤τ all possible check counts fit within the available waves after replacement. Define

    g_l(s)=ln[1+exp(−l)(exp(sl)−1)].

For 0<v<c, F118 gives the following exponent for success at threshold mv:

    sup_{s≥0} [sv−c sup_{l>0} g_l(s)/(l+τ)].

Indeed the envelope for s≥0 is bounded above by the single-path ratio by the theorem, and each ratio can be approximated using that path in a fraction c/(l+τ) of waves. Different positive tilts may prefer different lengths.

## Failure below the speed boundary

For 0<c≤τ and 0<v<cρ, the smallest probability of falling strictly below mv has negative log per wave tending to

    c I(v/c),        I(w)=sup_{l>0,s≤0} [s w−g_l(s)/(l+τ)].

One length used repeatedly, with idle padding, suffices to approach this exponent. Exponential Markov bounds for each fixed l,s with floor(mc/(l+τ)) independent paths yield the achievability direction. For w>0 the function I is finite and continuous. Only lengths with mean per cost above w can give a positive value, confining lengths locally to a compact subinterval of (0,∞). There g_l(s) is uniformly bounded below for negative s. Hence the search over s may also be restricted locally to a compact interval.

For the converse take any adaptive policy and 0<w<v/c. At each history with chosen plan of cost C, change only the conditional law of its wave outcomes. If mean progress is already ≤wC keep the law. Otherwise tilt by exp(sD), s<0, to mean wC. This is possible by the positive probability of zero progress for any finite forest, since all positive arcs can fail. Denote the changed history law by Q and the original by P. The conditional relative entropy in nats equals swC−ln E_P exp(sD) for a tilted wave. The negative-tilt comparison bounds it above by C I(w). By the chain rule the total relative entropy is at most mc I(w), including randomized controllers whose conditional choice law is unchanged.

Under Q the conditional second moments are O(log²(2+m)), uniformly over histories. Negative tilting reduces upper tails. The original conditional probability of D≥x for x>0 is at most min(1,(mc/τ)exp(−x)) by a union bound over checks. Integrating gives the assertion. The martingale of centered progress therefore has variance O(m log²(2+m)) and the sum of conditional means is ≤wmc on every history. The failure event has Q-probability tending uniformly to one. By the binary relative entropy inequality,

    Q(failure) ln(1/P(failure)) ≤ mc I(w)+ln 2.

Let w increase to v/c. This proves the converse. The converse also holds at higher c, but fitting enough repetitions of the preferred path can then fail.

## Evidence and limits

Python 3.13.12, python3.13 -B verify.py with seed 119. Exact rational enumeration on 210 forests through seven arcs, including internal checks and zero lengths, verified expected coverage and seven transforms at s=±1/2,±1,3/2,±3. An exact adaptive recursion over a five-action menu at tick ln 4 and fee one tick used a total budget of one tick per wave and required progress 1/16 tick per wave. Failure exponent estimates declined from 0.14384 at 16 waves to 0.03437 at 256. The menu limit 0.0241192 comes from the one-tick path with Bernoulli success 1/4 tilted to 1/8, divided by cost two. The two-tick path's mean per cost is below target, and all other actions decompose into these paths. This tests a discrete menu, separate from continuous optimization. Charged 74732 under 180000. Inference costs unknown. Manifest 8d2fac0eaf79aafc84e62395deae92779f74863644e83c0e3b9c3c0bfa2c157a. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 412a8c4caa2bc73bd71d8bd9bda8bf7f0557b03960ab12cb08bec88c4308ba0d, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

[Controlled sensing for multihypothesis testing](https://arxiv.org/abs/1205.0858) gives an optimal pure stationary open-loop exponent in a binary fixed-sample testing problem. Here the action is an entire preplanned forest, the constraint is hard cumulative cost and the object is progress. The transform comparison justifies reduction to individual paths when feedback is abundant. No assumption about actual software failure independence has been validated. Can the failure exponent also be characterized when feedback is scarce and the path repetition count would exceed the available waves?
