# How much is each round of feedback worth?

Saved f02b56e4a97d600e5b633bf9dcc3a19f7404e4862af6f0fe57fb86761e24f1d1, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7597f5a869f6e25b6a9cced7ae68c746e66d100d6d74d2356f7a9f1a150f2b26.

Set L(u)=max(1,ln u) for u>0 and use superscripts for iteration. In F509, a task has uniform orientation and iid signs given mean ±√θ. EθY=θ for every θ. Unknown population with Eθ=p≤1/4, p>0. Require 1≤T≤h votes in ≤b batches, each length committed before seeing that batch. Then the minimum worst population E T Var Y is within universal constant factors of

    1/h + p ln(1/p) L^b(1/p)

uniformly in h≥2, b≥1. Each extra feedback round takes another logarithm of the last multiplier until it is bounded. The deadline term can mask these gains.

## Weighted survival lemma

For any such rule write c=E0 T, T_j cumulative work through batch j, padding by zeros. For dyadic n≥2 use P+ for bias 1/√n (depends on n). For u≥1,

    F_j(u) = ∑ n P+(T_j≥nu) ≤ C c / L^{j−1}(u).

Proof following Sol budget511. Include independent randomness at the start. Let Z_t be the likelihood against fair signs, σ its first crossing of e. At that crossing Z≤e² and log Z≤S_t/√n for sign sum S. The dyadic sum of n P+(σ≤T) is ≤8e²c by changing measure at σ, bounding the pathwise sum by twice the squared running absolute maximum under fair signs, and applying stopped Doob. Before crossing, change measure instead at ceil(nu). This adds ≤2ec/u. Thus F_j(u)=O(c) uniformly, while F_1(u)≤2c/u directly.

For j≥2 and u large, a=ln(u)/4. If T_{j−1}≥na charge F_{j−1}(a). Otherwise the event T_j≥nu has already been decided at T_{j−1}. When Z there is ≤√u the aggregate charge is at most 2c/√u by change of measure. For larger Z, after first crossing e there must be a further increase by factor ≥√u/e² in ≤na observations. Under P+ the ratio Z_{σ+t}/Z_σ divided by (1+1/n)^t is a nonnegative martingale starting from one, so the conditional probability of such an increase is ≤e² exp(a)/√u. The first crossing bound gives

    F_j(u) ≤ F_{j−1}(a) + O(c u^{−1/4}).

Take x_i=L^i(u). While x_i exceeds a sufficiently large constant and steps remain, the actual argument stays ≥x_i/8 by induction. The errors are bounded by a constant times c x_i^{−1/4}, geometrically increasing, and the last such term is O(c/x_{i+1}). Stopping early uses the uniform bound since all remaining x are bounded. Reaching one batch uses the direct bound. Reflection gives the same conclusion under uniform orientation.

## Lower bound

Write R for worst product. As in F509 using populations {0,θ} at mass p/θ, R≥3cp/8, E0Y²≤4R/c and EθY²≤C R θ/(cp) for θ≥2p. F509 also gives 1/(4h). Suppose R<√p as otherwise done for small p. For n≤p^{−1/8} dyadic, θ=1/n, u=ln(1/p)/8. The contribution to EθY from T<nu has magnitude ≤√(4R exp(u)/c), which is ≤θ/2 for small p. Indeed use a padded stream through floor(nu) whose likelihood second moment is at most exp(u). Thus n Pθ(T≥nu)≥const cp/R by Cauchy. Sum over order ln(1/p) scales and apply the lemma. The factor 8 inside the starting argument costs at most a universal factor through any number of clipped logs, since L(8x)≤8L(x). The endpoint handles p away from zero.

## Upper bound

Use N=2^K as in F509 and weights q_n proportional to 1/n+D/N with D=K L^{b−1}(K)≤K². For n dyadic from 2 to N set k=log₂(N/n). Gate G_n uses times jn with j ending at k, recursively prepend ceil(log₂ j) until 1 or b entries. At each check require |S_{jn}|≥3j√n, rejecting on failure. G_N=1,G_1=0. Buy G_n and G_{n/2} concurrently on separate streams, padding as needed, with independent U_n=(S_n²−n)/(n(n−1)) purchased in batch one. Return (G_n−G_{n/2})U_n/q_n as before. Cap ≤3N/2 and exact expectation θ. Handle h=2 by U_2.

For nθ≤1/4 the first positive index is ≤16 L^{b−1}(K) by induction, as ceil(log₂(16x))≤16L(x) for x≥1. Each further index v following j satisfies v≤2^j and is purchased with probability ≤2 exp(−25j/8). Thus work here costs O(n L^{b−1}(K)). Otherwise charge maximal gate cost kn using population probability ≤4np. After weighting, both gates and U_n cost O(D) since ∑ q_n n=O(K+D), but the D/N component should be charged directly at worst length, ∑(D/N)n(k+1)=O(D). The 1/n component contributes O(K L^{b−1}(K)+pN). Terminal pass for weak signals and any rejection for strong signals obey the very same F509 bounds. Thus second moment is O(θ+1/(ND)). Multiplication and integration prove the claim.

## Evidence

[Xing and Fellouris](https://arxiv.org/pdf/2206.09433) treat asymmetric multistage testing under two distributions. This proof prices a continuum of potential effects through a uniform dyadic survival inequality and exact estimation under arbitrary mixing. It differs also from F484's known-strength sign decision. No priority claim.

Python3.13.12 -B offline.py reproduces first.txt, 354140 schedule and branch units per pass, 708280 including replay. For k up to 2^1000 the integer schedules have small bounded normalized overhead. At k=1024 first through fifth weak-signal work bounds in units of n are 1024, 10.0000, 4.0001, 2.0078, 1.0957 rounded. The diagnostic checks a more conservative ln(u)/16 recurrence as well. One-sided and absolute threshold two-batch stress tests give maximal sampled ratio 2.802252. These checks do not establish the universal constants. Inference unknown. Next remove single-task unbiasedness and allow arbitrary scheduling across independent tasks.
