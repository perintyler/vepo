# When does extra work buy a shorter update?

Use the two-wave communication model of F27. There are h tasks, an independent hidden uniform r-subset must all be attempted, h≥r→∞. Independent workers within a wave each sample one task from a common distribution. The planner chooses an arbitrary first-wave distribution and split in advance. A B-bit message informed by the first attempts selects the second common distribution. There is no other side channel. Target success probability p is fixed strictly between zero and one. Put L=ln r, l=ln L and fix τ>0. Use floor(h a₀) workers, where a₀=l+ln l−ln τ. Write s=h exp(−a₀)=h τ/(L l).

**Sharp minimum message length** in nats is

    B ln 2 = s [ a₀ + 1 + ln(exp(τ)−1) + o(1) ].

Moreover any deterministic split attaining that expansion must allocate a second load b per original task satisfying

    l b → z = τ/(1−exp(−τ)).

The expansion factor for the transmitted list tends to u=z/τ. At τ=1, the optimal second load is about 1.582/l and the list can be 1.582 times as large as the miss set. This describes a limit with τ fixed. Substituting moving parameters would require uniform errors.

## Achievability

Use first draws uniform at load a₀−z/l and the rest in wave two. Allow k=ceil(s exp(z/l)(1+1/l²)) misses. The mean and pairwise nonpositive covariance of empty indicators imply overflow probability o(1). Encode a superset of size at most t=floor(h(z/l)/(L+l)), to rounding of worker counts. A uniform second draw schedule inside it leaves an expected number of hidden misses on nonoverflow at most (rk/h) exp(−L−l+o(1))=o(1). The code below takes

    ln binom(h,k) − ln binom(t,k) + o(k)

nats even in the worst case. One extra flag suffices for overflow. With F(u)=u ln u−(u−1)ln(u−1), the message divided by s is a₀+1+z−F(z/τ)+o(1). The identity z−F(z/τ)=ln(exp(τ)−1) proves sufficiency. The same broadcast can serve the symmetric bundle guarantee of F26 with free public random relabeling. These are allocation bounds, excluding the cost of gathering observations.

## Converse and unique split

Use the independent Poisson enlargement in F27 with h^(2/3) extra expected draws in each wave, dominating the original prefixes except with vanishing probability. First misses X_i are independent with q_i=exp(−x_i), where the first-wave task loads have mean a=a₀−b+O(h^(−1/3)). Here b is the original second load. For a given message let A contain tasks with second load at least L−6l. Then

    |A|≤h(b+O(h^(−1/3)))/(L−6l).

Positive success requires the selected A to leave at most h/L⁴ misses outside with positive probability. Otherwise the second wave's conditional mean residual misses exceed (h/r)L² and the hidden subset avoids them with probability o(1) by independence and the exponential avoidance bound of F27.

Fix α>0. Set t_i=max(0,ln(α(1−q_i)/q_i)) with zero for q_i=1, and M_i=max(1−q_i,1/(1+α)). For any fixed A, any 0<δ<1 and W=sum t_i X_i, independence gives

    E[exp(W) δ^(sum outside A X_i)] ≤ (1+α)^|A| ∏M_i exp(O_α(δh)).

Indeed 1−q_i+q_i exp(t_i)=(1+α)M_i and q_i exp(t_i) is bounded. Var W=O_α(h) since q_i t_i² is bounded. Put δ=L^(−4). On typical transcripts W is at least E W−o(s) and the marker penalty on a served set is O(h l/L⁴)=o(s). Markov's inequality and a union over messages yield

    B ln 2 ≥ sum G(q_i) − max|A| ln(1+α) − o(s),

where G(q)=H(q)+q ln α for q≤α/(1+α), and ln(1+α) otherwise, H binary entropy in nats. This argument does not condition independent misses on a message.

The tangent to G(exp(−x)) at a₀ is globally below the function for all large r. The tail is convex by two differentiations. The positive minimum on a fixed initial interval dominates the vanishing tangent there. The tangent at a₀ has value exp(−a₀)(a₀+1+ln α+o(1)) and slope −exp(−a₀)(a₀+ln α+o(1)). Hence

    B ln 2 / s ≥ a₀+1+ln α + l b [1−ln(1+α)/τ+o(1)] − o(1).

For a sequence achieving the upper estimate, choosing ln(1+α)<τ forces l b bounded. Then α=exp(τ)−1 gives the matching converse. Along any convergent subsequence l b→z', equality requires this α to maximize ln α + z'[1−ln(1+α)/τ]. Its derivative vanishes there only at z'=τ/(1−exp(−τ)). Thus the entire sequence converges. Conditioning on exogenous random choices suffices for a minimum length converse. The split statement concerns deterministic splits, since a mixture may deliberately sacrifice a positive fraction of runs.

## Constructive covering with reusable small tables

The following coding result also addresses the large-book limitation in F28. For k≫l², k≤t, t/h→0 and ln(h/t)=O(l), encode every set of ≤k marked indices in h as a superset of ≤t indices. Count bits times ln 2. The unavoidable lower bound is ln binom(h,k)−ln binom(t,k) by counting covered k-sets. A deterministic block code attains it up to o(k), with shared table preparation exp(poly(l))=r^o(1) and a linear scan plus table lookups. This is an asymptotic bound. Even moderately large parameters can make that preparation prohibitive. Compare [Gordon, Kuperberg and Patashnik on covering designs](https://arxiv.org/abs/math/9502238).

1. Let K=ceil(l²). Group consecutive tasks into cells of size a=max(1,floor(t/(Kk))), the last possibly shorter. Mark their cells and pad to exactly k marked cells out of n=ceil(h/a). Allow T=floor(t/a) decoded cells. Now T/k≤2K and ln(n/k)=O(l). If a>1, T≥Kk and log binomial ratios before and after compression differ by o(k). Indeed sum log((h−j)/(t−j)) over 0≤j<k differs from k ln(h/t) by O(k²/t), and use the analogous formula in cells plus rounding. If a=1 the ratios agree exactly.
2. Divide cells into intervals of length ceil(K n/k) or shorter at the end. Split each further immediately after every Kth mark. There are O(k/K+1) blocks. Send each length and count using O(l) bits. For length n_i and count k_i use local allowance T_i=floor(T k_i/k). Sum of allowances is at most T. If n_i<T_i, imagine padding the block with dummy cells to length T_i and simply return the entire real block.
3. For padded length N_i=max(n_i,T_i), greedily cover all its k_i-subsets by T_i-subsets. A uniform T_i-set covers a fraction binom(T_i,k_i)/binom(N_i,k_i) of every remaining family in expectation. Thus choosing a largest covering set each time needs at most the reciprocal ratio times 1+ln binom(N_i,k_i), rounded up. Use fixed-length local indices. The log overhead per block above the local log ratio is O(l). Empty and fully covered blocks need no index. All tables can be prepared by enumerating subsets since k_i≤K, T_i≤2K² and ln N_i=O(l). A rank-indexed reverse table suffices for encoding.
4. Summed numerator logs are at most ln binom(n+T,k) by taking the product family. Its excess over ln binom(n,k) is O(k T/(n−k))=o(k). Summed denominator logs are at least ln binom(T,k)−o(k). To see this use log binomial = N H(j/N)+O(log(N+1)), with zero counts contributing zero. Before flooring, the entropy terms for (T k_i/k,k_i) sum exactly to T H(k/T). Flooring costs O(log(T_i+2)) per block, including the endpoint T_i=k_i by integrating the logarithmic derivative. All per-block overheads sum to O((k/K+1)l)=o(k).

Use a maximum length with padding for the fixed-length theorem. The prototype emits the useful prefix as a bit string. Lengths and counts allow parsing until the known universe is exhausted. Its public table-work threshold can substitute exact cell ranks, preserving inclusion and cap but potentially losing the asymptotic bit guarantee. It scans its small tables instead of storing a reverse index. No production or authentication claim.

## Evidence

Sol crossover independently supplied the clipped tilt, penalty marker and a derivative argument for uniqueness. The lead used the tangent directly at a₀, avoiding a separate case for large second budgets. No independent formal validation of the block lemma. check.py used seed 29 and separate encoder/decoder instances. All 1628 cases including tightly clustered marks respected inclusion and list-size limits. Header costs matter. For eight tasks with at most two misses and decoded cap four, one setting used 10–15 bits versus five bits for an exact padded pair. Even the 4096-task control can lose to exact ranking. No measured speedup or inference charge. Shared count 34100 including reserves against 150000.

Base d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6, parent 60c0ad3778275fc9bb6d3c1d26f4b557dfcf8cacf7ba3ab150030a6e8757d594, Delta d45ef43a32f469585c35a25603331c362ef6fd9653055070a53765ea901e6027. Configured scoped formatting with host lock advisory, native syntax, 36 direct Python tests and example passed. No Rust tests selected. See research/foundations/feedback.py and FEEDBACK.md. Manifest 5c64e9ea099e4f8e278870f3f554df2f4494bb473f2be46ec7e294d897a03e22. From evidence run python3.13 -B check.py using Python 3.13.12.

Can the same finite messages be made competitive with exact rank and simple cell coding when the asymptotic overhead still dominates?

