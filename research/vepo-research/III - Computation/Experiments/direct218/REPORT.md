# A separate search budget for the third template

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden deterministic scanner and authorized proof model as closure212, pair213 and promise214, unlimited local computation. Worst-case expected ratio against minimum pivot count is at most

    (1/4 + c²/20) N + O(√N),   c=(√19−2)/3.

The coefficient is 0.280913356811 rounded up, improving the 0.287525 bound of promise214. The hidden-ID lower bound remains N/4+O(1). This is a query theorem. It does not assert a speedup for a known scanner. Related [prediction-robust algorithm design](https://arxiv.org/pdf/2407.17712) balances good advice and bad advice. Here a pilot changes which mistake needs protection.

## Branch on an independent pilot

Fix an optimal cover of size m and choose h=ceil(√N). Probe h uniform distinct rows and draw an independent uniform permutation of all N rows. Never repeat a payment. Every return to service requires the full raw-leaf and template proof. Ordinary recovery from rank x pays all omitted rows up to x, then proceeds normally, stopping upon complete coverage. Its total cost is at most max(x,M) plus separate work, where M is the last rank of the fixed cover. For m≥4 even N probes suffice. For m=3 ordinary permutation from the outset gives expected cost 3(N+1)/4 plus pilot. Use this when at least three templates appear in the pilot.

If the pilot shows only A, try the predicted all-A minimum cover when its size is at most three. This serves every one-template input with m≤3, because template geometry and known inputs name all leaf keys. Otherwise scan the permutation paying every row. At the first sight of B, even during the cover trial, run the A sweep below once. After that sweep, or at any later step, as soon as at most h labels remain unknown under the two-template prediction, pay those unknowns and try the predicted minimum cover if of size at most two. Try this finish only once. If predictions break or proof fails just continue ordinary scan. Thus m=3 retains its ordinary bound plus the sweep and O(h).

Run pair213's A sweep to completion, charging each failed A prediction to a distinct B. Stop immediately on a third template or a contradicted deduction and resume ordinary recovery. The unconditional expected number of probes of any nonpilot type D on the single-template pilot branch is bounded by

    sum over types D of |D| exp(−h |D|/N) ≤ 3N/(eh).

This pays for failures even when labels are adaptive. Each true A probe in a consistent prediction would label more than h remaining rows, or cause contradiction. For m=3 with a hidden class, transitive predictions may be false. To enforce the bound, use direct assignments from actual proofs alone for the sweep, ignoring transitive inferences until after the sweep. A probe of a true A therefore contributes as predicted or aborts. No assumption on the third class is needed.

For clarity the completed sweep examines every still unknown candidate i once. Infer assignments from paid leaves at the first A/B divergence as in pair213. If hypothetical A for i would determine more than h unknown labels there, probe i. Otherwise pass. Known A rows need not be probed when transitive closure is enabled afterwards, since their full hypothetical effect will then be applied. Unknown sets shrink. With m=2 the optimal A row, if still unknown, has at most h residual targets. By the rank of the optimal B row, every other label is known by propagation from the two owners, since each actual first divergence leaf is held by one of them. Thus the finish succeeds by this rank plus O(h) extra probes and sweep failures. That rank has unconditional mean (N+1)/2 even conditional on the independent pilot.

## Two pilot templates

At progress k pay through rank F(k)=floor(c k²/N), then consider rows through k skipping any predicted under two-template implication closure. Keep k increasing by one. Exit immediately to recovery on contradiction or sight of a third template. If all labels are predicted, try the predicted minimum cover when its size is at most two, then recover on failure. Recover at k=N if necessary. Sol's concern was an optimal third row whose actual disclosures are absent from its hypothetical tail. The forced prefix is independent of any such prediction.

If m=2 all implications are sound. A target whose first divergence leaf is supplied by owner of rank a is assigned by a. All labels are assigned by M=max(a,b), with b the other owner's rank. Charge that target if its rank is at most max(a,F(M)). For a nonowner its conditional rank is uniform excluding a,b, so its payment probability is bounded by this cutoff divided by N plus O(1/N). Owners cost at most two. In continuous ranks x=k/N, s(x)=cx², the leading ratio coefficient is bounded by

    U₂=1/4 + ∫₀¹ s(x)²/4 dx.

Indeed the extra payment region for a fixed owner's targets has a<b and a<s(b), with increment s(b)−a. Divide by two. Distinct rank sampling and rounding in these integrals change the coefficient by O(1/N), by coupling independent uniforms to rounded ranks, resampling ties and using Lipschitz s.

If m=3 and the two pilot templates are the only ones, ordinary early recovery is not guaranteed. In this case the same sound assignments finish by the last of **three** owner ranks. Recovery costs at most M plus overhead. Otherwise exactly one optimal owner C has a third type. By rank k if C has rank at most F(k) and both other owners have rank at most k, cost is bounded by k plus overhead. This only needs forced discovery of C, since any earlier recovery is harmless. Thus

    U₃=∫₀¹ (1−x²s(x))/3 dx.

This is precisely where the old ledger's s(x)³ was loose. Conditional on any independent two-template pilot the fixed owners retain uniform distinct permutation ranks. Tail probabilities use F(k)(k−1)(k−2) ordered triples for k≥2. The integrated error is O(1/N).

Now U₂=1/4+c²/20 and U₃=1/3−c/15. Equalize. Weight U₂ by 2/(2+3c) and U₃ by the complement. The integrand is a convex quadratic in s with minimum cx² pointwise. Thus this pair of pessimistic charges cannot be improved by a different deterministic prefix curve. This does not prove optimality among algorithms.

## Evidence

Python 3.13.12 test.py all. 1813132 checks and work units, enumerating distinct ordered owner pairs and triples for N=3 to 37, finite tail sums through N=65536, and a pointwise dual grid through denominator 1600. These checks concern the rank ledger, not scanner executions. Finite identities and the pivot ownership argument are Lean targets. Next exploit the structure still unused after the third template appears, or protect classes separately.
Evidence manifest SHA-256 9a6d72e4b0d1bd0ac74c1ef0f36f52b6c52eb3adb62981eae2378e8a0997a4f5.
