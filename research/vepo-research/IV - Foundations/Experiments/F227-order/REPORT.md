# The dimension of independent products prices feedback

Use b² candidates, one mark and F226's panel model. In every trial at most b fair signs under the null must be k-wise independent (2≤k≤b). Under alternative i the joint law is multiplied by 1+X_i/2 if present. Outcomes are fresh conditional on panel choice. The controller retains the estimate and receives all observations, while the executor sees at most 2^B command transcripts given its coins. Require success at least 0.8 at every location. Optimize over panel designs, command policies and allowed observation laws. Computation and return bandwidth are free.

Let H=k ln(eb/k). This has the order of the logarithm of the number of orthogonal squarefree products of degree through floor(k/2) guaranteed by k-wise independence. Indeed this count is Σ_{j≤floor(k/2)} binom(b,j). The binomial estimates follow from (b/j)^j≤binom(b,j) and Σ_{i≤j} binom(b,i)≤(eb/j)^j.

1. With unrestricted feedback, achieving T≤Cb trials requires Ω_C(b H) command bits, uniformly in k. Both O(b) trials and O(b H) bits suffice.
2. With R≥2 batches and k≤√b, achieving T≤Cb ℓ_R(b²) trials requires Ω_C(b H ℓ_R(b²)) bits and a design achieves both orders. The order of the trial bound is necessary, by F224. Constants are uniform in R. The ℓ operator iterates max(1,ln x).
3. More generally for t=T/b, y=ℓ_{R−1}(b²)≥8192, t≤y/4096 and ln(b/k)≥1000(t+1), the number of bits determining just the second allocation is Ω(b H ln(y/t)). For R=2 this matches the F226 interior construction with its word length changed to O(H) when t≥512 ln(2 ln b).

These statements concern sufficiently large b. The unrestricted result interpolates all the way to k=b. The limited-depth one leaves open growing ℓ_R and k extremely near b. Indeed multiplying by ℓ_R throughout would exceed the O(b²) bits needed to send survivor masks for the flexible F224 construction.

## Upper bound

A binary linear observation map with O(H) seed bits suffices. This uses the established [connection of codes and limited independence](https://www.cs.tau.ac.il/~shpilka/publications/RabaniShpilka09.pdf#page=4). Choose d so that 2^d exceeds Σ_{j<k} binom(b−1,j). Add each successive column in the binary vector space of dimension d outside the sums of fewer than k earlier columns. Such a column exists by counting. All sets of at most k columns are linearly independent. Thus their signs given by inner products with a uniform seed are independent. The identity map is another option at d=b. This argument is constructive with potentially large setup time.

As in F225 send a consistent seed for every nonterminal panel. The sign law under each mark has the same support as under the null. Replaying the scheduling algorithm needs only the resulting signs. F224's fully flexible construction uses O(b ℓ_R) trials and works with these marginals. With sufficiently many rounds ℓ_R=1. F226's two-batch construction sends seeds only for O(b ln((ln b)/t)) initial trials. The lower bounds below address the controller's ability to send arbitrarily chosen instructions in place of the seeds.

## Arbitrary depth lower bound

Recall the [limited-independence moment method](https://epubs.siam.org/doi/abs/10.1137/s089548019223872x). For a weighted sum Y of up to b signs with coefficients in [0,1], every even d≤k gives

    E Y^d ≤ (bd)^(d/2).

Indeed the moment is unchanged under full independence, when a nonvanishing term must have paired indices. Count at most d^(d/2) pairings with at most b choices per pair. Thus for any fixed 0<δ<1 and all sufficiently large b,

    Pr(Y≥δ b) ≤ exp(−c_δ H).

Take d=max(2,2 floor(kδ²/16)). It is at least a constant times δ² k. When d>2 the ratio δ² b/d is at least 8b/k. For d=2 the values of k are bounded in terms of δ, so log(δ² b/2) has order ln(eb/k). This proves the tail estimate.

Use the F225 thinning argument. Write M=b², r=ceil(32(C+1)), A=1.5^r. Clip each coordinate likelihood after r observations. Under the null the expected clipped exposure weighted by terminal likelihoods is at least r(0.8M−A) by change of measure at each coordinate stop. Select h=ceil(T/r) uniform trial indices with replacement, padding if needed. Their union U has size ≤M/8 for large b and expected sum of stopped likelihoods ≥0.35M, since each coordinate counted N_i times before clipping is retained with probability at least N_i/(2r).

For a fixed U, an increment of that sum divided by A is a weighted sum as above, conditional on the past. Take λ=c_δ H/2. The conditional exponential moment of λ times the increment divided by bA is ≤exp(λδ)+exp(−λ), by the tail bound and the deterministic maximum. After at most Cb trials take a sum over all 2^B possible sets, fixing independent seeds and thinning indices, then apply Jensen. This gives

    0.35M ≤ M/8 + (bA/λ)[B ln 2 + Cb(λδ+1)].

Take δ=1/(100 A(C+1)). As H→∞ the conclusion follows. The moment bound applies to each set under the true schedule, without conditioning on a data-dependent command.

## Limited feedback lower bound

As in F226, U consists of positions receiving at least r=floor(y/16) probes through batch two. Then |U|≤Mt/r and on average over marks the mark lies in U with probability ≥0.7. To recall why, take thresholds floor(ℓ_{R+1−j}(M)/16) at each batch j≥2. After the second batch the average probability of each first crossing is bounded by √(32t exp(−15z/16)) for the preceding scale z, by changing measure on the preceding history stopped at that many allowed probes and Cauchy. The scales starting at y at least double and these errors sum to less than 0.01. The average success probability without any crossing is at most √(exp(ln M/16)/M).

Fix the coins. Delete indices receiving more than ceil(32t) probes in the fixed first batch. They contribute at most 1/32 to the average target probability. On remaining indices the full first likelihood Z_i is at most A=1.5^ceil(32t)≤(b/k)^0.014 by the condition on ln(b/k). Their expected null mass in U is at least (0.7−1/32)M after averaging coins. They have variance at most A individually and zero covariances. Delete every remaining coordinate on any first panel with sum of remaining Z_i above 2b, computing these sums before this second deletion. The expected mass lost is at most 2Abt=o(M), as in F226. The positive excess of total mass above M has expectation at most √(MA). Thus with probability bounded below, U retains mass at least M/2.

### Distinct tuples

On each such history give retained members of U probabilities w_i proportional to Z_i. The maximum weight a≤2A/M, and each panel has mass at most q₀=4/b. Draw p=floor(b H/128) entries successively without replacement proportional to remaining weight. We have pa≤1/2, since

    pa ≤ (1+ln(b/k))(b/k)^(−0.986)/64.

For a fixed trial panel let χ_S denote the product of its signs indexed by S. With h=floor(k/2), distinct χ_J of size h are orthonormal. For any d>k,

    Σ_{|S|=d} w(S) |E χ_S| ≤ q₀^(d−h/2) a^(h/2) √(h!) / d!,

where w(S)=∏_{i∈S}w_i and S ranges within the panel. Split S=I∪J disjointly with |J|=h. For fixed I, Bessel gives Σ_J |E χ_I χ_J|²≤1. Cauchy on w(J) contributes at most (a q₀)^(h/2)/√(h!). Sum w(I) using q₀^(d−h)/(d−h)! and divide by binom(d,h). Sol order227 independently obtained this splitting estimate and the inclusion bound below.

An S of size d occurs in the tuple with probability at most (p/(1−pa))^d w(S), by assigning draw positions to its elements. Expanding the product of likelihood factors in this trial, terms through k vanish except the constant. Therefore the expected absolute deviation of the null product mean from one, over these retrospective tuples, is at most

    √(h!) (a/q₀)^(h/2) exp(p q₀/(2(1−pa)))
    ≤ exp(−0.12 k ln(b/k)).

For the last estimate use h!≤h^h, h≥k/3, h a/q₀≤(b/k)^(−0.986) and p q₀≤H/32. All constants have slack since ln(b/k)≥1000. Summed over at most bt trials this is o(p), uniformly as b grows. Indeed t≤ln(b/k)/1000, and k ln(b/k) grows at least logarithmically in b on this domain.

For any fixed tuple the sum of absolute deviations is a deterministic cost for the first design, using fresh null signs to evaluate each expectation. At least half the retrospective tuple probability is on tuples with cost ≤p by Markov. Each has drawing probability at most (4/M)^p ∏ Z_i by the remaining mass bound. Hence on the event in question the sum of ∏ Z_i over these distinct low-cost tuples within U is at least (M/4)^p/2.

For each fixed U in the command family, the null expectation of that sum is at most (Mt/r)^p exp(p) by trial independence. Only indices surviving the first deterministic deletion need be considered, and the history-dependent second deletion can be dropped for this upper bound. Summing over possible sets gives

    Ω(1) ≤ 2^(B+1) (4e t/r)^p.

Since r≥y/32 and y/t≥4096 this proves claim 3. When k≤√b and t≤Cℓ_R the condition on ln(b/k) holds for large b as R≥2. At sufficiently large y depending on C, ln(y/t)≥(ln y)/2. Otherwise t is bounded and claim 1 handles the lower bound on all commands, giving claim 2.

## Evidence and limits

Run Python 3.13 -B codes.py to generate greedy columns for widths through twelve and check every small subset plus the weighted Bessel bound. Run weighted.py to enumerate weighted draws without replacement including cases with triple or quadruple dependencies and an independent control. Run tails.py to exhaust limited-independence parity samples through width thirteen and check even-moment tail parameters. Counts 134937+108000+100187 guarded structural cases excluding local loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 5be17351ff572285e923364aa8ecdb5019146bc59e8b84573ffffddc564cb9d8. The transfer from limited independence to command complexity is the object of study. No empirical software speedup or priority claim.

Next test an executable codec that switches between outcome words and survivor ranks. Distinguish actual logical communication from the observations' raw sample size.
