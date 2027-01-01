# The price of the first feedback message

Set M=b², b≥2. Use F225's fresh pairwise orthogonal signs under the null, density 1+X_i/2 on a panel containing mark i and unchanged law otherwise. Require success ≥0.8 for every mark. Use any panels of size at most b with any permitted joint law per panel. Commands determine the schedule given the executor's coins. Information supplied to the executor costs bits, returned measurements are free and the controller retains the answer. At most R batches are permitted, each allocated before its observations arrive. Worst-case trials T=bt.

Write ℓ_j for the j-fold iteration of max(1,ln x). The following constants are uniform in R, asymptotically as b grows.

* For R≥2 the optimal trial order is b ℓ_R(M). Every protocol within a fixed factor C of this order requires Ω_C(b ln b ℓ_R(M)) command bits, and some pairwise design attains both orders. When ℓ_R(M) grows unbounded the lower bound already applies to the choices for batch two.
* With exactly two available batches and 512 ln(2 ln b)≤t≤(ln b)/4096, minimizing over designs with trial allowance bt gives command complexity Θ(b ln b ln((ln b)/t)). Thus at the optimal two-batch trial scale the number of bits is of order b log b log log b. The result covers arbitrary overlaps in the initial batch.

The first claim excludes one batch because a fixed schedule needs zero commands. The claim concerns an attainable scale together with lower bounds at any constant multiple, allowing constants in the trial budget for the construction. The [iterated logarithm in round-limited search](https://proceedings.mlr.press/v65/agarwal17c/agarwal17c.pdf) is established. The issue here is how much of the evidence must be communicated back as instructions.

## Reduction to the second allocation

Let y=ℓ_{R−1}(M). Suppose y≥8192 and t≤y/4096. Put r=floor(y/16). Let U be the set allocated at least r cumulative observations through batch two. It is determined by first-batch measurements and coins and has size ≤M t/r. Empty batches are allowed for padding.

Under a uniform mark, the probability the mark belongs to U is ≥0.7. Here are details. For j=2,...,R set y_j=ℓ_{R+1−j}(M), r_j=floor(y_j/16). Thus y₂=y, y_R=ln M and y_{j+1}=exp(y_j). For j>2 consider the event that the number of observations of i first reaches its batch threshold at j, considering thresholds only from batch two onward. Its probability under alternative i, averaged over i, is at most

    √(exp(y_{j−1}/16) t/r_j) ≤ √(32t exp(−15y_{j−1}/16)).

The event is known before batch j, the null average is ≤t/r_j, and on that event the history likelihood equals its version stopped after r_{j−1} probes of i. The latter has second moment at most exp(y_{j−1}/16) by predictable normalization as in F224. Apply Cauchy. The sum is below 0.01 since y_j at least doubles and t≤y/4096. Success without reaching any threshold is at most √(exp(y_R/16)/M) on average by the same argument on disjoint guesses. This proves the assertion, including R=2.

Fix all procedural coins independent of the inputs. The first batch is now deterministic. Write Z_i for its likelihood ratio stopped after r probes of i. Then under the null, averaging over the coins too,

    E₀ Σ_{i∈U} Z_i ≥ 0.7M.

For i with fewer than r first probes this changes measure on the entire first batch. For i already having r probes the event is certain and the stopped likelihood has mean one.

## A retrospective tuple argument

Let A=1.5^r≤b^0.051. We have Z_i≤A, E₀Z_i=1, E₀Z_i²≤A and E₀Z_i Z_j=1 for distinct indices by orthogonality. Hence Var₀(Σ Z_i)≤MA. Call a first panel bad on a history if the sum of its Z_i exceeds 2b. The expected total mass on a given bad panel, counting zero when good, is ≤2A. Indeed the mean is ≤b and variance ≤bA, and for a value s>2b one has s≤2(s−b)²/b. Delete every coordinate on any bad panel. Expected lost mass is ≤2Abt=o(M). By concentration of the total mass and the displayed lower bound on the selected mass, with probability bounded away from zero U retains mass at least M/2. Formally the total expected excess over M is ≤√(MA), so the event has probability at least 0.4−o(1).

On each such history draw p=floor(b ln b/32) coordinates with replacement from the undeleted part of U with probabilities w_i proportional to Z_i there. The maximum atom a is ≤2A/M. Each first panel has probability mass q≤4/b. This sampling is used only for the proof.

For a tuple I define its cost using the fixed first design. On trial h let F_h(I) be the product of the factors 1+X_i/2 over tuple entries i whose likelihood includes h, counting multiplicities. Define

    c(I)=Σ_h |E₀ F_h(I)−1|.

These expectations refer to fresh null panels independently of the history used to draw I. The deterministic test c(I)≤p depends only on the design and tuple. Freshness gives E₀ ∏_{i∈I} Z_i=∏_h E₀ F_h(I)≤exp(c(I)) for every fixed tuple.

For a fixed panel telescope its expected product as tuple positions arrive. Given the prefix let F be its product, with k included factors, and let Q contain the panel indices still informative on trial h under the fixed cap. The expected absolute change of the null product mean on adding a random entry is

    (1/2) Σ_{i∈Q} w_i |E₀ X_i F|
    ≤ (1/2) √(a q) ||F||₂ ≤ (1/2) √(a q) 1.5^k.

This is Bessel's inequality for the orthonormal signs, followed by a pointwise bound. It holds with repetitions. Averaging the prefix gives a multiplier at most (1+q/2)^p≤b^(1/16). Thus the expected cost under the retrospective sampling is at most

    p · bt · (1/2) √(8A/b³) b^(1/16) = o(p).

Sol tiltmoment226 independently obtained a version telescoping log costs. No independence between different coordinates of a panel beyond orthogonality has been used.

Consequently at least half the mass of the p-fold product on the retained set is on tuples of cost ≤p. For each fixed possible U define W(U) as the sum of ∏ Z_i over all such low-cost tuples drawn from U, including repetitions. On our event W(U)≥(M/2)^p/2. For a fixed U its null expectation is at most (Mt/r)^p exp(p). Conditional on procedural coins there are at most 2^B possible sets. A sum bound and Markov give

    0.4−o(1) ≤ 2^(B+1) (2e t/r)^p.

Since r≥y/32 and y/t≥4096, this proves B=Ω(b ln b ln(y/t)). It is enough to bound just the number of possible second allocations. In particular this argument allows a controller to choose its second batch using every detail of its initial measurements.

## Endpoints and constructions

For t≤Cℓ_R(M), if y is sufficiently large depending only on C, the conditions above hold and ln(y/t)≥(ln y)/2. Otherwise ℓ_R(M) is bounded depending on C and the F225 lower bound with bounded t applies to all commands together. The trial lower bound from F224 uses just the individual likelihoods, including for orthogonal panels. Its optimal flexible schedule is executable via the short words of F225 with O(ln b) command bits per nonterminal trial.

For two batches let f=ceil(512 ln b/t). Repeat the initial partition ceil(32 ln(32(1+f))) times, then retain ceil(M/f) candidates. Put those into panels of size up to b and repeat ceil(32 ln(32 M)) times. Choose the largest final mean. By threshold 1/4 and Markov the first loss probability is ≤1/32 and by union bound the final loss probability is ≤1/32. For large b in the displayed interior range the first repetition count is ≤t/2 since t≥512 ln(2 ln b), and the number of final panels is ≤2b/f. Their repetitions cost at most bt/2 in total. Encode all initial observations by F225 words. This costs O(b ln b ln((ln b)/t)) bits and matches the converse.

## Checks

Run Python 3.13 -B tuple.py. Enumerate all four-trial Walsh histories on overlapping triples, choose the heaviest four positions and check every ordered triple with repetitions. There are 105 different chosen subsets. The largest fixed product mean for distinct entries is 1.125 and with repeats 3.0625, showing why assuming product means of one would fail. The largest ratio of retrospective average absolute cost to its bound is below 0.125. Run scales.py for logarithmic checks of error, deletion, tuple and budget estimates at large scales. Counts 187609+11439 structural cases excluding local loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 6cc165f094098baca665bbf912b14fca361ead86dd2360e2cfbdfd8d8fe5018f. No empirical runtime or priority claim.

Next interpolate using k-wise independent observations. Does the information scale track the dimension of the system of orthogonal products?
