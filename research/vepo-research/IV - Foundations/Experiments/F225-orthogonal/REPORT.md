# Pairwise independence changes the command threshold

Take b² candidates, b≥2, width b, one hidden location, and ρ=1/2. Each trial under the null returns fair signs on the chosen panel, pairwise orthogonal. Their joint distribution can depend on the panel and is fresh given the past. Alternative i multiplies this law by 1+X_i/2 when the panel contains i, otherwise by one. As in F224 only the controller sees the measurements directly. Any information it supplies to the executor counts toward B, which bounds log₂ transcript cardinality given the public coins. The controller retains its estimate. Target success is at least 0.8 at every location.

**Theorem.** With unlimited menu and feedback depth the best observation design achieves Θ(b) trials with Θ(b log b) bits. Every admissible design achieving T≤Cb needs Ω_C(b log b) bits. With independent signs F224 instead requires Θ(b²). First and second moments of the null signs and all one-coordinate tilted probabilities agree. Higher moments determine how much control information is necessary.

Even the best pairwise design needs Θ_d(b log b) trials on an optimized menu of size at most b^d for fixed d≥1. More quantitatively every design satisfies

    T ≥ c b log b exp(−4 ln K/ln b).

Thus O(b) trials require K≥exp(Ω(log b log log b)). Below we also give a construction with K≤exp(O(log² b)) and B=O(b log b).

## Lower argument

Stop each likelihood after r observations of that coordinate, writing L_i(t) for the stopped value, A=1.5^r, N_i for the number counted up to the horizon T and Z_i=L_i(T). Then

    E₀ Σ N_i Z_i = Σ E_i N_i ≥ r(0.8 b²−A).

The equality changes measure at the earlier of termination and the r-th own observation. Correct guesses with fewer observations cost at most A times their null probability. A second expression for the middle sum is the sum over trials of null expected pre-trial likelihoods of the selected coordinates still counting, by change of measure before each probe. These arguments use only a predictable choice and the specified likelihood per trial.

For a fixed set U let S_t=Σ_{i∈U}L_i(t). It is a null martingale. Each increment is half a sum of at most b signed pre-trial weights from U. Its conditional variance is exactly one quarter the sum of their squares by orthogonality. Thus |ΔS|≤bA/2 and summed predictable variances are ≤r|U|A²/4 on every history, even under adaptive sampling.

Use the elementary [Bennett exponential estimate](https://webee.technion.ac.il/people/sason/martingales_FnT_draft.pdf#page=25). If increments Y≤1 have nonpositive conditional means and predictable second moments summing to at most v, then

    E exp(λ ΣY) ≤ exp((exp(λ)−1−λ)v),   λ>0.

Indeed exp(λy)≤1+λy+(exp(λ)−1−λ)y² for y≤1 by the integral Taylor remainder. Iteratively compensate the conditional second moment in the exponent.

### Bits

Suppose T≤Cb. Choose r=ceil(32(C+1)), independent of b. For sufficiently large b the exposure lower bound exceeds 0.7rb². As in F224 take h=ceil(T/r) uniform trial indices with replacement. Their panel union U retains each counted coordinate with conditional probability at least N_i/(2r). Pad deterministically if needed. Thus E₀ S_T(U)≥0.35 b² although |U|≤bh≤b²/8 for large b.

Fix the independent shared seed and thinning indices. Enumerate the at most 2^B possible unions. For each fixed set the martingale bound applies under the actual adaptive schedule. Conditioning on the chosen transcript would invalidate this argument, as Sol bennett225 emphasized. Apply the estimate to Y=ΔS/(bA) with v≤r/4 and λ=(ln b)/2. Taking the maximum by a sum of exponential moments and Jensen gives

    0.35 b² ≤ b²/8 + (b A/λ)(B ln 2 + r√b/4).

Hence B=Ω_C(b log b). The constants can deteriorate rapidly with C.

### Menu

Now take r=floor((ln b)/4) for large b, so A≤b^0.102. For each fixed allowed panel U, apply the estimate to increments of ln(b+S_t). Each such increment has conditional mean ≤0 by concavity, is at most ln 1.5, and has absolute value at most 2|ΔS|/b. Predictable second moments sum to at most r A²/b. Set λ=(ln b)/4. Then exp(λ)r A²/b tends to zero. At every fixed time t,

    E₀ max_U S_t ≤ 2b (2K)^(1/λ)

for large b by the λ-th moment bound and λ≥1. Use the pre-trial expression for total exposure. Summing this bound over T trials gives the stated inequality, adjusting the absolute constant at bounded b. A fixed partition repeated O(log b) times suffices by concentration. Thus polynomial menus lose a logarithm even with the most favorable orthogonal observations.

## Constructive design

For a panel of size at most b, put k=ceil(log₂(b+1)). Assign distinct nonzero binary vectors of length k in deterministic order. Return signs (−1)^(a·z) for their binary inner products with a common uniform k-bit word z under the null. This [linear construction of pairwise independent bits](https://www2.seas.gwu.edu/~hoeteck/s13/ho/lec7.pdf#page=10) has orthogonal coordinates. Tilting by one coordinate's density leaves the other marginals unchanged. A controller can reconstruct a consistent word from the signs by linear elimination. It may send that word to tell the executor how to advance a shared deterministic algorithm. Charge all k bits even if there are several consistent words. No free observation channel to the executor is used.

Let m=ceil(ln b). Split b initial blocks of b candidates into regions of at most m blocks. Within each region with s>b survivors sample them in consecutive panels, using ceil(C(j+1)) repetitions at halving step j from zero, then retain the best ceiling half. A sufficiently large absolute C gives total probability of losing the mark there below 0.1 by the F223 threshold argument. When s≤b, measure these finalists together for ceil(C' ln b) trials and compare all final means globally. At most b² candidates participate, so a suitable C' suffices by concentration. Only one region has the mark.

Within each region the nonterminal panel count at step j is O(m/2^j), since that stage runs only for s>b. The repetition-weighted total is O(m). All nonterminal observations can therefore be sent as commands in O(m log b) bits per region. Both sides know when to stop and how to order survivors. No final measurement is sent. There are O(b/m) regions, so total cost is O(b) trials and O(b log b) bits. The possible local command strings index all needed panels within that region, yielding exp(O(log² b)) panels altogether. This is an existence and on-demand generation bound.

With unconstrained panels the same word transmission simulates the R-batch flexible construction of F224 in O(b ℓ_R(b²)) trials and O(b ℓ_R(b²) log b) bits. Its concentration and Markov upper bound needs only the stated marginals. The depth lower bound there uses just the individual likelihood factors and remains valid. No matching bit claim for every R is inferred.

## Evidence

Python 3.13 -B walsh.py verifies the linear moments through dimension seven and replays every nonterminal word in seeded global halvings through width 32. The sampler folds a negative word across a coordinate bit with probability one half when marked, giving exactly the required tilt. These fixtures cover the unconstrained-menu implementation. moments.py exhausts adaptive Walsh histories at width three through horizons four and five, every thinned sequence and every fixed triple. It checks clipped exposure, retention and two moment bounds. Structural counts 90937+138496 excluding local loops. Inference unknown. No empirical Vepo speedup or assertion of absolute priority.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest faa6b9ac08861c70517e3f67f9328660f4a9acbef56cf104945658515ba35400.

Next distinguish preliminary evidence collected in fixed panels from adaptive regrouping. Must two batches spend even more command bits, and is the menu gap genuine?
