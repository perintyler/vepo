# Communication law for a controller and a stateful executor

There are M≥2 independent coordinates, one with sign mean ρ∈(0,1/2] and the others fair. Each fresh trial can probe any b distinct coordinates, 1≤b≤M. The controller receives the outcomes, the executor sees only scheduling commands and can remember prior instructions. Shared code and random coins independent of the target are free. The command transcript has at most 2^B possibilities after fixing the shared coins. Timing, framing and any data-dependent stopping information visible to the executor must fit. The estimate stays at the controller. Require at least 0.8 probability of correct identification for each target.

The optimal worst trial count is

    Θ( ρ^(−2) { log M + (M/b) [1 + log_+( M/(B+1) )] } ).

In particular at b=√M the optimal flexible rate needs order M total command bits. A fixed schedule with no communication is possible if allowed a logarithmically longer horizon. This answers the objection of Sol traffic_check. Unlike the per-choice information in F221, these bits need only be sent once, regardless of the number of repeated trials. The model is directional and excludes any cost of observing or returning outcomes. A worker who sees its own measurements can make different choices without such communication.

## Lower bound by terminal exposure counts

The Ω((log M+M/b)/ρ²) baseline follows as in F219 by forward information and null observation counts. For the extra factor take A=M/(128(B+1)). It suffices to treat log A≥8. Let r=ceil(log A/ρ²). Under the all-fair law stop each likelihood at its first crossing of A, its r-th own observation or the horizon. Write L_i for this final stopped likelihood and N_i for the observations it used.

Averaged over locations, correct guesses without a crossing or exhaustion have probability at most A/M under their respective alternatives. Thus crossings or exhaustion account for at least 0.8−A/M. If average exhaustion probability is at least 0.3, then sum_i E_i N_i≥0.3Mr. Otherwise the average crossing probability is at least 0.4. Under the null each crossing probability is at most 1/A. By binary data processing on the stopped transcript,

    ρ² sum_i E_i N_i ≥ M (0.4 log A − log 2).

In either case sum_i E_i N_i ≥ Mr/8 using log A≥8.

Now C_i is the number of times actually commanded for coordinate i, clipped only at r. The distinction matters. The executor generally cannot reconstruct N_i since likelihoods use private observations. But N_i≤C_i and C is fixed by commands and public randomness, so

    Mr/8 ≤ E_0 sum_i N_i L_i ≤ E_0 sum_i C_i L_i.

For any fixed admissible count vector c, sum c_i≤bT and c_i≤r. The product of (1+c_i L_i/(rA)) over i has null expectation one by conditional independence and predictable stopping, even conditional on the public seed. Since L_i≤1.5A, this implies

    E_0 exp(sum c_i L_i/(2rA)) ≤ exp(bT/(rA)).

Apply the exponential variational bound conditionally against the product of the marginals of C and L given the seed. This is a [mutual information selection bound](https://proceedings.mlr.press/v51/russo16.html). The actual expected weighted count is at most 2bT+2rA B log 2 since the conditional information is at most the command entropy. The last term is less than Mr/16. Consequently T≥Mr/(32b), as required. This works even when repeating a panel costs no further instructions, with no assumption of independent selection choices.

## Constructive upper bound

Clip B to M, calling the result P. Put v=floor(P²/(16M)). If v=0 use a fixed partition into panels of size at most b, repeated O(log M/ρ²) times, and take the largest empirical mean. This meets the bound because P<4√M. Pad short panels deterministically and ignore extras.

Otherwise start with the same predetermined partition and repeat it O((1+log(M/v))/ρ²) times. Retain the v candidates with largest averages. Marked survival probability exceeds 0.95 with a suitable constant, by concentration for the marked coordinate and Markov on the number of ordinary averages above ρ/2. Since v≥P²/(32M), this stage meets the time bound. Send the rank of the selected set among v-subsets. The two parties now agree on a sorted list of survivors. Pack it into consecutive groups of b and repeat as needed, ignoring padding. Halve the list while its size exceeds b, sending one membership bit per current survivor after each stage. As in F219 use fresh samples with order (stage+1)/ρ² repetitions, then simultaneous estimates on the final panel for O(log(2b)/ρ²) trials. The total additional trial cost is O((v/b+log(2b))/ρ²). The stage sizes and repetition counts are predetermined. No extra framing or timing information is required.

Later masks use at most 3v bits in total by geometric decrease with rounding. Thus the command bound is at most

    1+v log₂(eM/v)+3v ≤ P.

For the inequality replace v by P²/(16M) in the increasing expression. Use that x(log₂(16e/x²)+3) increases up to x=1 on (0,1], where x=P/M, and P≥4 if v≥1. Smaller budgets use no commands. The formula includes endpoints where the final logarithmic discrimination cost alone dominates.

## Checks

Run Python 3.13 -B code.py. Check combinatorial ranking and inverse over every subset through side fifteen and the integer budget bounds for M through 360. Run check.py to enumerate adaptive histories for M=5,b=2,T=7 under three cyclic choices of public tie-breaking. Check terminal exposure identities, domination by clipped commanded counts, every subset product moment and the entropy inequality. Counts 130870+49152 guarded structural cases. Inference unknown.

The comparison with [distributed hypothesis testing under information constraints](https://proceedings.mlr.press/v291/kazemi25a.html) concerns what travels over the constrained channel. Here only instructions count, and the adaptive controller itself sees the uncompressed data. No empirical communication saving or absolute priority is claimed.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest dda2812e620a2157b881bc6a5fea7419a2e0a8088d7f71230f5a561f7d20ea65.

Next implement the command stream and a replaying executor. Can distributing the sufficient statistics among workers change the price from linear to sublinear?
