# Feedback without a hard batch limit

Saved 7763fed1199f06539d66a895203e33bb9911d9af8c773f414c90f1aace9f04f4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence deba6c7682a91243e4fa3fcbeaa24b6b3e876ab9a81ea9cfec4e2a19b15dcd11. Keep F486, now assuming F(u)~C u^(2α) near zero. Allow any stopping rule. Put J(x)=((1+x)ln(1+x)+(1−x)ln(1−x))/2, the one-vote divergence from the fair coin. For minimum expected votes plus L times error,

    α<1    R(L)=Θ(L^(1−α))
    α=1    R(L)~C (ln L)²
    α>1    R(L)~E[1/J(x)] ln L.

Through F482 these give the same orders for placement at L=n². The two asymptotic constants above also transfer unchanged at α≥1 since multiplying L by any fixed positive constant leaves the leading terms unchanged.

[Lai, Theorem 1](https://www3.stat.sinica.edu.tw/statistica/oldpdf/A7n12.pdf) studies one-sided Bayes tests in exponential families with density exponent q and a time-dependent likelihood boundary. Under regular densities the corresponding exponent here is q=2α−1. Its cases q<1 and q>1 anticipate the two outer regimes with a stronger sharp result in the first under its assumptions. We give a direct binary argument including q=1, allowing prior mass asymptotics without a density, and geometric inspection. No novelty claim.

## One rule suffices

Inspect at rounded powers of ρ>1, omitting duplicates and including a cap M=ceil(L). With sample mean z of ±1 replies stop and return its sign as soon as

    t J(|z|) ≥ ln(M/t).

Break a terminal tie arbitrarily. Under truth plus and advantage x, the likelihood of any sequence with nonpositive mean relative to fair is at most (1−x²)^(t/2). Under fair votes the relevant tail has probability at most t/M by the elementary Bernoulli exponential bound. Therefore integrated mistake cost per inspection is O(t E exp(−t x²/2))=O(t^(1−α)), using the dyadic bound of F486. By symmetry the other truth has the same estimate. Summing on the geometric grid gives O(L^(1−α)), O(ln L), O(1) respectively.

For fixed ε>0, let

    t_x = (1+ε)(1+ln₊(M J(x)))/J(x).

At t≥t_x the required empirical divergence is at most J(x)/(1+ε). There exists η>0 uniform in x such that J((1−η)x)≥J(x)/(1+ε), by continuity including the ratio limit at zero. Thus failure to stop has probability at most exp(−t η² x²/2). Summing the geometric tail gives

    E_x N ≤ min(M, ρ t_x + O_{ρ,ε}(1/x²)).

Indeed the first grid point beyond t_x is at most ρ t_x+O(1), and later grid gaps times their tail bounds sum to O(1/x²). For α<1 split at x=M^(−1/2) and sum over doubling intervals. The lower range costs O(M^(1−α)); the upper adds a convergent factor proportional to Σ(1+j) 2^(−2j(1−α)). For α>1 use integrability of 1/J(x), divide by ln L and take ρ and 1+ε down to one.

At α=1, J(x)~x²/2. With v=x² and G(v)=F(√v)~Cv, for any fixed small v₀>0,

    ∫_[1/M,v₀] ln(Mv) dG(v)/v ~ (C/2) ln² M.

Integrate by parts, first on a small neighborhood with |G(v)−Cv|≤δv. The remainder is O(δ ln² M) plus boundary terms of order ln M. Outside the neighborhood the cost is O(ln M). The cap covers the lower range at O(1). Replacing J by x²/2 changes the leading integral by arbitrarily small relative error on shrinking neighborhoods, and the additive 1/x² term integrates to O(ln M) above the split. This proves the critical upper bound.

## Converse

At α<1 restrict to x≤δ/√M. Under either truth the first M votes are close in total variation to fair by F486. Even revealing this x, a decision forced by M has conditional error bounded below by a positive constant when δ is small. Force any rule to decide by M. Its original error plus its probability of exceeding M is at least this constant, so conditional cost is Ω(L). Multiply by the mass.

For α≥1 restrict attention to policies attaining the upper orders. Write e_i(x) for conditional error under truth i. Comparing with the opposite truth at y, stopped drift of log likelihood followed by binary coarsening gives

    E_{i,x} N · d(x,−y) ≥ (1−e_i(x)) ln(1/e_{1−i}(y)) − ln 2,

where d is Bernoulli divergence parametrized by signed advantage. For each fixed x,y the increments are bounded and integrable stopping suffices. The expectation is finite almost everywhere. Random seeds contribute zero divergence.

For α>1 choose y in (0,δ) with opposing error O_δ(ln L/L) by averaging. On x≥u>0 the integrated e_i term is negligible, since 1/d(x,−y) is bounded there. Also d(x,−y)≤d(x,−δ). Divide by ln L, integrate, let δ and then u decrease to zero and use monotone convergence.

For α=1 follow Sol stopping487. Fix δ,η small and integrate for x between L^(−1/2+η) and a small constant x₀. Some opposing y≤δx has error O_δ(ln² L/(Lx²)) by averaging. Uniformly d(x,−y)≤(1+o_{x₀→0}(1))(1+δ)²x²/2. In the resulting lower bound on sample cost the integrated e_i(x) correction is O_δ(L^(−2η) ln³ L), and additive log terms cost O_δ(ln L ln ln L). The preceding Stieltjes integral with lower cutoff v=L^(−1+2η) gives (C/2)(1−4η²) ln² L to leading order. The factor two from divergence cancels the half. Sum over truths and let the slacks vanish. Comparing only with the opposite truth at the same x would lose a factor approaching four near zero.

## Finite checks

Python3.13.12 -B offline.py reproduces first.txt. Equal prior, F(x)=x^d for d=1,2,4 and at most 64 or 192 replies. For an ordered path with j positive votes among t, write f(t,j) for likelihood under plus. Beta integration gives f(t,0)=1/(2^t binom(t+d,d)), and marginalizing the last vote gives f(t,j+1)=f(t−1,j)−f(t,j). Reverse each row under minus. Compare stopping with paying both path weights and summing the two child values, dividing by two at the root. This yields exact capped values. At L=256 and d=1, the fixed optimum 39.8125 reproduces F486. A 192-vote cap yields 29.4223 compared with 34.56372 in two batches. At d=2 and L=1024 normalized cost is still only 0.404, a warning against finite extrapolation from the asymptotic equivalent. Charged 751176 cells including replay. Inference unknown. Next ask how much task calibration a fixed number of worker agreement measurements can certify.
