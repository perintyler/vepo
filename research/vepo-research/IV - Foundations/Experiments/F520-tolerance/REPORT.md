# Uniform small bias still costs exponentially many probes

Saved 761dd9d535bb4c84ed4773cb3170eee76c740dfa0cd25bfb00f97ff1df971727, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7da41a19b52e14a7e9f65d757ed3e0d71f520aa22db7f14ba401ce0ac4eb04b3.

In F519 replace exact unbiasedness on every tape by additive conditional bias ≤C/(1+3^d), any fixed C, still requiring second moment ≤4. The same asymptotic query lower bounds persist. This is a tape problem. The hard tapes need not come from the shared-source population.

## Adaptive Gaussian comparison

Given two centered N-dimensional Gaussian laws with covariance matrices P,Q⪰aI, let D=Q−P have entries bounded in magnitude by η. Reveal at most s coordinates adaptively, counting distinct coordinates. With transcript laws in the same order,

    KL ≤ s²η² (ln(2N)+1)/a².

When queries are chosen independently of observations one may instead use s²η²/(2a²). This works with strongly correlated baseline coordinates. Compare [Aaronson and Ambainis, Gaussian Distinguishing](https://arxiv.org/pdf/1411.5729), where the reference has independent coordinates. No priority claim.

Proof. Include the seed and pad to s distinct observations. For each realized sequence S let U=P[S]^{-1}, V=Q[S]^{-1}, E=D[S], and z the observed values. The density on a branch is the marginal Gaussian density on S restricted to the branch, since all decisions use observed coordinates only. Twice the log likelihood ratio is bounded above by

    tr(UE) − zᵀUEUz + zᵀU E V E U z

by concavity of log determinant and the exact inverse resolvent identity. The first two terms sum to zero **in expectation**. They are minus twice the derivative of log transcript density along P+uD at zero. Integrate over the fixed branch regions, sum over finitely many sequences and average over seeds. Differentiation is justified by Gaussian tails uniformly near zero on this finite family. This cancellation avoids conditioning on a selected sequence as if it were predetermined. Sol identified the missing feedback control in the naive regression estimate.

At every prefix S, for each fixed coordinate i, g_i=D[i,S] U z is a Gaussian-innovation martingale under P. Appending one entry adds a predictable coefficient times a fresh standard normal by the Schur complement. The coefficient squared is exactly the increase of D[i,S] U D[S,i], bounded in total by sη²/a. Thus at termination each g_i is subgaussian with this proxy. The last quadratic term is ≤s max_i g_i²/a. Integrating the union tail gives the displayed result. For predetermined S, use the sum of the s chosen second moments directly.

## Application

Write N=8^d, B=(J−2I)^{⊗d}, W=4^d/(1+3^d), t=0.1(2/5)^d. Let |B| be the spectral absolute value, equal to (2I+J/2)^{⊗d}. Use Gaussian tapes with covariance

    I + t offdiag(|B| ± B).

Each dominates 0.8I since |B|±B is positive semidefinite and removed diagonal at most (5/2)^d+1. Entry differences are ≤2t. Take signs. By the arcsine formula each off-diagonal product expectation changes in the direction B_ij by at least 4t/π. The centered quadratic is W yᵀB y/N², so its two means differ by ≥4tW(1−1/N)/π. This dominates the allowed bias because tW(1+3^d)=0.1(8/5)^d.

Data processing from real observations bounds sign transcript KL. Cauchy applied to the difference of densities factored through their square roots bounds output mean difference by a constant times √KL, since both second moments are bounded. Consequently s=Ω(W/√d) adaptively and Ω(W) nonadaptively. F519 gives the matching exponential upper bound.

## Evidence

Python3.13.12 -B stable.py reproduces second.txt. Initial floating angle subtraction lost precision. AMEND.md records a stable half-angle calculation, with the same threshold. Presum 258000 per pass, 774000 including initial and replay. Rational three-coordinate resolvent checks on adaptively selected prefixes and numerical gap checks through d=50. The finite check does not integrate the sequential score. Inference unknown. Next turn the sampling and scoring construction into an auditable offline planner.
