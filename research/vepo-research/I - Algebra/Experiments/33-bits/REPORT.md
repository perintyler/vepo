# How much of a first wave must be communicated?

After verified Round 10 (92dc3ef1facc56d2c6a0a318cf8fdf80b9e5780e64acffadcc8d62e9bbe802ea), take Foundations' anonymous dispatch model with two waves and all h tasks required. Fix the first length n and any common distribution p. Each worker independently attempts one task. An encoder sees the entire first list and sends b bits selecting a second common distribution q for N=m−n fresh independent workers. No other feedback. Success means every task attempted. Counts are deterministic, synchronization cost excluded. A randomized encoder can select its best message and public coins can be fixed for this single objective.

Write L=ln h, ℓ=ln L, u=h/L. For any fixed s≥1 and m/h=ℓ+s+O(1/L) let α≤1 be the positive solution of α−ln α=s. The minimum worst-case message length for any fixed success target strictly between zero and one satisfies

    b ln 2 = u α (ℓ + 1 − ln α) + o(u).

Thus at s=1 even fully nonuniform policies need essentially the bits to specify the missing subset. In leading units of u log₂ L bits, a fixed fraction 0<ρ≤1 buys optimal worker cost per task ℓ+ρ−ln ρ+o(1). This second statement follows by bracketing fixed offsets s above and below the inverse curve. The unlimited-message lower threshold is ℓ+1+o(1). The model concerns attempted tasks, independent of their actual success at engineering.

## Upper bound

Use n/h=ℓ−ln α rounded to a worker. Uniform first draws leave mean αu+o(u/L²) pending. Variance is at most the mean by pairwise negative covariance of miss indicators. With probability tending to one at most k=⌈αu+u/L²⌉ remain. Enumerate all subsets up to k plus one overflow message. By Stirling the logarithm of the count is k(ln(h/k)+1)+O(k²/h+ln h), as claimed. Uniform second draws on the reported set leave probability at most k exp(−N/k)=O(1/L) of missing any. Empty sets can be ignored. This is an existence argument. For subset encodings see [Raman, Raman and Satti](https://arxiv.org/abs/0705.0552).

## Why arbitrary bias cannot save the second term

Let c=N/h, β=exp(c−s), K count first misses and μ=E K. Jensen gives μ≥h(1−1/h)^n≥βu(1−O(1/L)). Since Var K≤μ, the relative error is at most 1/L with high probability. N<h/L² is impossible for success bounded below. Otherwise consider

    S(q) = {i : N qᵢ ≥ L−5ℓ}.

If at least h/L³ currently missing tasks lie outside S, their conditional expected number still missing after wave two is at least (h/L³)(1−(L−5ℓ)/N)^N=(1−o(1))L². Conditional variance is again at most the mean. Thus conditional success tends uniformly to zero for such histories. This bound applies to the selected q, with no union over messages.

With probability bounded below, K is concentrated and at most |S|+h/L³. Since |S|≤c h/(L−5ℓ), first c is bounded by exponential versus linear growth. Then μ=O(u) and β≤c+O(ℓ/L). For s>1 the lower root gives c≥α−O(ℓ/L). For s=1 the quadratic maximum of c−exp(c−1) forces |c−1|=O(√(ℓ/L)). In both cases β≥α−o(1/ℓ). Sol dispatch_bits independently established the first-order lower bound by discarding high-miss labels. The next step preserves the additive term.

Replace counts by independent Poisson counts with means tᵢ=npᵢ. Conditioning on total n returns the exact multinomial process by cancellation of factorials. This event has probability Θ(1/√n). The self-information I of the missed subset under the independent law is a sum of Bernoulli self-informations with mean Σ F(tᵢ), where F(t)=H(exp(−t)) and H is binary entropy in nats. The variance per term r(1−r)ln²(r/(1−r)) is bounded, using continuity at endpoints. Chebyshev for deviations u/L gives probability O(L⁴/h), still o(1) after conditioning. Any such typical mask has actual point probability ≤exp(−E I+o(u)), including the conditioning cost O(ln n). Compare the [Poisson occupancy method](https://randall.math.gatech.edu/Randalgs/mitzbook.pdf).

For r=exp(−t), F''(t)=r(ln((1−r)/r)−1/(1−r))>0 at t≥2. Its tangent at τ=n/h=ℓ+s−c+O(1/L) lies below F there. On [0,2] the tangent is uniformly O(ℓ²/L), and only O(u) labels can have tᵢ<2 because each has constant or larger actual miss probability. Sum the tangent and use Σtᵢ=hτ. Thus

    E I ≥ h F(τ) − o(u) = u β (ℓ + 1 − ln β) − o(u).

For a fixed message the possible subsets of up to h/L³ misses outside S number exp(o(u)), even by listing their names. Inside S there are at most exp(O(u)) choices. Along a subsequence with c→α, at least βu−o(u) misses must lie inside, leaving only o(u) places unused. The binomial bound reduces that count to exp(o(u)). Union over 2^b messages and typical masks must give positive probability. This proves the result on those subsequences. On any convergent subsequence with limit c>α, the extra Θ(uℓ) in the entropy lower bound absorbs the O(u) counting loss. These exhaust potential limits. Independent Sol entropy_review checked the conditioning cost, tangent, mask count and double root.

## Finite checks

Set n=N=h and p uniform for h=2 through 7. Restrict decoder choices to uniform distributions on nonempty supports, allow the encoder to select the better response for each first miss mask, and exhaust all 10,548 unordered distinct two-support codebooks. Inclusion-exclusion agreed with forward propagation of all visited masks. At h=3 the best constant, one-bit and full updates attain 20/27, 31/36 and 35/36. At h=2 one bit already suffices for certainty. At h=3 through 7 the one-bit improvement is strict in both directions. This finite oracle makes no claim of optimality over biased decoders. For h=100,000 and cap floor(u), exact enumerative length including overflow was 42,580 bits versus 43,150.44 from the expansion. Finite tests do not prove a limit.

No Slot changes, private Delta 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538, clean Vepo 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Python 3.13.12 in this directory with assertions and pipe failure propagation

    python3.13 -B code.py | diff - result.txt

No timing, inference cost unknown. No general priority claim. The next question is how task equivalences and shared proof obligations change the required message.

Evidence manifest SHA-256 c34abfe552f5495d08b652f65114d0e1a033f508acc9b96d58ed30854be0e96a.
