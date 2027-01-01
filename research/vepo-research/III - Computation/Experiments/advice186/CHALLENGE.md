# Independent paper challenge
2026-12-19T20:37:29Z

For the model in PLAN.md, let w=(a,d,d), with each action labeled by the unique ternary mask on which it incurs loss. The first pack loses on the two-live mask. A first singleton on either row loses on that row's one-live mask. Hidden185 gives safe completions attaining these losses for suitable singleton orientations. With arbitrary orientations the diagonal entries remain lower bounds. The both-dead mask incurs zero cost under these completions, so the upper bound can encode it as an arbitrary ternary symbol.

Let b_M(D) be the minimum fixed-width advice to guarantee total loss at most MD. For λ>0 set
$$
S(λ)=\sum_i\frac1{1-e^{-λw_i}},\qquad
q_i(λ)=\frac1{S(λ)(1-e^{-λw_i})},\qquad Z(λ)=1-1/S(λ).
$$
Then, for D≥0, the limiting rate in bits per pair is
$$
\lim_{M\to\infty} b_M(D)/M
=\frac{E(D)}{\ln 2},\qquad
E(D)=\sup_{λ\ge 0}\{-λD-\ln Z(λ)\}.
$$
Use the continuous limits at zero. The curve vanishes for D≥(1/a+2/d)⁻¹ and equals ln 3 at D=0 in nats.

## Adaptive lower bound

Choose source masks independently with law q(λ). Reveal each mask to the analysis after the strategy commits its first action on that group. Even with arbitrary interleaving and adaptive ordering, the next first-touched mask is still independent with law q(λ), conditional on this enlarged history. The conditional exponential moment of its diagonal charge is 1−q_i(1−e^{-λw_i})=Z for every choice i. Induction gives moment Z^M for the summed diagonal charges, which lower-bound true regret. Each advice strategy covers source probability at most exp(MλD)Z^M. Taking the union over 2^b strategies proves the finite lower bound. At D=0 the corresponding exact finite answer is ceil(M log₂3), attained by coding a zero-loss action for each input from a family of size 3^M. This also follows by taking λ→∞. Variable-length advice under a convention allowing all strings of length ≤b changes the counting lower bound by at most one bit.

## Product mass and small-block construction

For each source word x, draw center actions independently with law q(λ). Exponential tilting by exp(−λ times loss) has normalizer Z^M independent of x. Its mean loss per coordinate is
$$
m_x(λ)=\frac1M\sum_j\frac{w_{x_j}q_{x_j}(λ)e^{-λw_{x_j}}}{Z(λ)}.
$$
At zero this tends to (1/a+2/d)⁻¹ for every x, and at infinity it tends to zero uniformly. Thus for 0<D≤(1/a+2/d)⁻¹ and fixed small ε choose λ matching D−2ε. A common finite upper bound on λ works for all x and M. Under the tilted law the loss lies in [M(D−3ε),M(D−ε)] with probability at least 1/2 for large M, uniformly, by independence and the bound on the variance of each charge. Undoing the tilt shows the ball of x has q(λ)-product probability at least (1/2) exp(−M E(D−3ε)). The choice of λ depends only on the source type.

For each type, O(M exp(M E(D−3ε))) independent centers from its chosen law cover the whole type with positive probability by the union bound over at most 3^M words. The union of these covers with polynomially many types proves the upper exponent as ε tends to zero. For larger D, monotonicity suffices. At the endpoint, apply Jensen with the source mask drawn from q(0). Under this law, all actions have mean c=(1/a+2/d)⁻¹, so each action has exponential moment at least e^{-λc}. Its mixture against q(λ) has moment Z(λ) by symmetry and the defining equalizer identity. Hence E(c)=0. Continuity of E on D>0 follows from convexity and finiteness.

There is no need to build the exponentially large full-length codebook. Use blocks of length k=floor(log₃ M), taking k≥1. Enumerate all 3^k words and centers for that block, and run the deterministic greedy set-cover algorithm on their radius-kD incidence relation. If a cover of size K exists, each greedy selection covers at least a 1/K fraction of what remains, so the greedy cover has size O(Kk). The product-mass argument ensures its logarithm per block is at most E(D)/ln 2+o(1). Reuse this same cover on all complete blocks, send fixed-width block indices, and send zero-loss actions on the fewer than k leftover coordinates. The per-pair rounding cost tends to zero. Naive greedy setup and storage are polynomial in M. This establishes an asymptotically sharp constructive rate with sublinear block size, without a claim of finite-length optimality or fast practical encoding. Treating inferred advice as bytes would additionally require the specified advice framing and setup cost model.

Paper only. No tests, builds, web research, or measured execution. Inference cost unknown.
