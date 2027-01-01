# Four batches approach full efficiency while exact depth diverges

Saved 75e23c92be777760b3809a72eb6ceb60c49315fac8a200a86299fd1968a28f4d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 87318ac0cee5444ab8d840a10103d8e14f89f1654b00c7398c026089f11d979a.

Use F626 with m matching errors, d=m+2 positions left unqueried, r=1 allowed miss, K=2m+1 stars, n=K+d. This meets the F619 audit regime. Efficiency is relative to fully sequential success, which can itself be tiny. In contrast with [semi-adaptive approximation for diminishing returns](https://proceedings.mlr.press/v134/esfandiari21a.html), here the payoff requires every member of a hidden union.

**Theorem.** As m grows, two batches have efficiency tending to zero, three have an optimum converging to a constant strictly between zero and one, and four attain 1−o(1). Matching exactly takes floor(log2 m)+2 by F627.

## Conditional recursion

Use F628's random order and condition on sequential success E. For a first batch of b fresh positions and at least one further batch, exceeding T, the number of positions before isolate r+1, loses. Otherwise let l be the remaining untouched pair count and r' the remaining allowed misses. Buy all known mates later, reserving cost. The best relative value is

    E[ 1{b≤T} V_remaining(l,d,r') | E ].

Here V is optimal efficiency in the reduced problem. Indeed after the first batch skip revealed mates in the random order. On b≤T, E requires exactly sequential success on the remaining unknowns with the reduced allowance. Conditional on the history before imposing E they are uniform. Divide the unconditional continuation probability by the original sequential value to get the formula. The optimal continuation can condition on l and r', which are observed.

## Two-batch transition

The following uniform estimate was supplied by Sol. For l≤d, d→∞ and r' in {0,1}, let H=l−S count pairs wholly before the residual stopping threshold, given sequential success. F628 gives

    p_(j−1)/p_j = 2j(d+l−j)/[(l−j+1)(l+r'+j)].

If l/√d→c finite, H converges to Poisson(c²/2). Indeed the inverse ratio tends to c²/(2j) for each fixed j when l grows, and is bounded by (l+1)(2l+1)/(2dj). This gives factorial tail domination and handles bounded l as well. For first size l+r'+u, success conditional on H=j requires j≥u and has probability (r'+2j) falling (j−u) divided by (l+r'+j) falling (j−u). A falling product beyond its available count gives zero. Thus for growing l, at bounded j only u=j has nonvanishing probability. Maximizing yields the largest Poisson mass M(c²/2), also valid at c=0 by taking u=0.

If l/√d→∞ then V_two→0. Put A=l+d−√(d²+2dl), diverging but ≤(2−√3)l. Replacing the ratio denominator by l²−j² gives crossing at A with log derivative 1/A. On |j−A|≤2A^(3/5), the replacement changes the log by O(1/l) and second derivative of the replacement log is O(A^−2). Summation from the nearest integer yields relative weights exp(−(j−A)²/(2A)+o(1)) uniformly in the inner window. The exact ratio increases by differentiation, so beyond this window geometric tails have total relative weight O(A^(2/5) exp(−Ω(A^(1/5)))). Peak probability is asymptotic to 1/√(2πA). In the window the falling-factorial ratio decays geometrically in j−u with base at most 1−1/√3+o(1). Summing bounds gives the claim.

## Three batches

Write x=√3−1, σ²=2−√3. F628 gives G_m=(S−xm)/√m converging conditionally to G normal with mean zero and variance σ². Take b with (K−xm−b)/√m→y. On b≤T the remaining length T−b of the successful prefix is approximately (y−G_m)√m. Among these positions each singleton represents one untouched pair. The number of singletons has hypergeometric mean (T−b)S/T and variance at most T−b. The expected number of complete pairs in the tail given S is at most m(T−b)²/[T(T−1)]. Thus on any bounded window of G_m with b≤T,

    l/√m = (y−G_m)/√3 + o_P(1).

The conditional recursion and uniform two-batch transition give the limiting efficiency

    L(y) = E[ 1{G≤y} M((y−G)²/6) ].

The optimum tends to max_y L(y). Any sequence of optimizing sizes has a subsequence with scaled offset converging in the extended reals. At minus infinity survival probability vanishes. At plus infinity the singleton mean divided by √m diverges on typical histories, and the variance bound implies l/√m diverges in probability, forcing zero continuation efficiency. Every finite offset is attainable by rounding. M is continuous, including at mode ties, and tends to zero at infinity. Hence the maximum is positive, attained, and strictly below one since any finite y has positive normal upper tail.

## Four batches

First choose b=floor(K−xm−m^(2/3)). Conditional on E this survives with probability tending to one, leaving l=O_P(m^(2/3)) unseen pairs since each requires a remaining prefix position. Next buy l+r' fresh probes. This cannot exceed the residual threshold l+r'+H. At most H groups remain untouched. From the inverse ratio bound, E[H]≤(l+1)(2l+1)/(2d) in each residual state. Thus the new size is O_P(m^(1/3)), by truncating to bounded multiples of m^(2/3) and applying Markov's inequality. Two more batches therefore attain efficiency tending to one, by the c=0 result. Each earlier batch reserves all known mates for cleanup.

## Evidence

Python3.13.12 -B -P offline.py. 1186438 units including replay. Exact finite optimization over fresh probe counts and first outcomes at m=2,4,8,16,24,32. At 32 the optimal relative values for two, three and four batches are 0.245429, 0.901983 and 0.999525. Rounded one-batch zeros are small positive values. The near-unity four-batch values need not increase monotonically. The exact-ratio peak computations in floating arithmetic approach the predicted Poisson peaks at c=1,2,3. A truncated midpoint grid estimated the limiting three-batch maximum near 0.8087 at y/σ near 1.58. This numerical value is illustrative, not a certified extremum. Inference unknown. Next operationalize finite-batch policies and check model misspecification.
