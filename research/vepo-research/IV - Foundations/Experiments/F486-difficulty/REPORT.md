# A power law induced by shared task difficulty

Saved 7763fed1199f06539d66a895203e33bb9911d9af8c773f414c90f1aace9f04f4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence db49d8bb947d8055e33458b1121f0f60d0d6d051554ccb27f1d662966fbad5cc. Given the binary truth and a latent problem-specific advantage x in (0,1), workers independently answer correctly with probability (1+x)/2. Truth has a fixed interior prior independent of x. Suppose P(x≤u) is between positive constant multiples of u^(2α) near zero for fixed α>0. Pay one per vote and L per wrong decision. For fixed b≥1 adaptive batches with arbitrary widths the minimum expected total cost has order

    L^(1/S_b),    S_j=1+α+…+α^j.

By F482 the same order applies to finite placement regret plus forecast charges with L=n² in the incompatible regime. Replacing the distribution of reliability by its mean changes the rate from polynomial to logarithmic. This difference persists with unbounded within-batch parallelism.

[ Chernoff's sign problem ](https://digicoll.lib.berkeley.edu/record/112885/files/math_s4_v1_article-06.pdf) and [Bather's Bayes sign test](https://www.cambridge.org/core/journals/mathematical-proceedings-of-the-cambridge-philosophical-society/article/abs/bayes-procedures-for-deciding-the-sign-of-a-normal-mean/EA8A6752D548912F64021CFE565766B2) analyze sequential decisions on an unknown drift. Here the focus is a hard cap on adaptive batches, binary signals, a prior mass exponent and matching bounds without logarithmic losses. No priority claim.

## Lower bound

Use Sol difficulty486's fair-vote comparison. Let R be the cost of any policy. Under Q give it independent fair votes with the same private randomness. Put t₀=1. At step j cap the width for the analysis at

    w_j = ceil(C max(1,R) t_{j−1}^α),   t_j=t_{j−1}+w_j.

For either truth and x≤δ/√t the law of t votes differs from fair by arbitrarily small fixed total variation ε for sufficiently small δ. Indeed the fair second moment of its likelihood ratio is (1+x²)^t≤exp(δ²). The prior mass of this range is at least c t^(−α).

The first violation at j can be determined with t_{j−1} votes by stopping the simulation at any earlier violation. Conditional on that small-advantage range its probability is bounded by R/(w_j c t_{j−1}^(−α))≤1/(Cc), using worker charges. Its fair probability is at most this plus ε. Choose ε small depending on b and C large. Under Q all caps hold with probability at least 3/4. On these histories the output is determined using at most t_b votes. Under Q the two possible outputs partition this event. Transfer each part to the opposite truth with x≤δ/√t_b, losing at most ε in conditional probability on each. Thus R≥c' L t_b^(−α). Since t_b=O(max(1,R)^S_{b−1}), this gives the stated lower bound.

## Upper bound without a uniform confidence cutoff

Set B=L^(1/S_b), K_j=B^S_{j−1}. Choose fixed p₁=0 and p_{j+1}>2α(1+p_j/2). After j batches let Z_j be the largest absolute vote sum divided by the square root of its own batch width among those batches. Set Z₀=0. Buy

    m_j = ceil(K_j/(1+Z_{j−1})^p_j).

Decide using the sign of the batch achieving Z_b, breaking ties by a fixed convention. Increasing the exponents matters. A fixed taper may shrink a late batch enough to undermine its use for screening still later ones.

Let W_j be the maximum through j of the absolute centered sums divided by their own square roots. Conditional on x and truth, P(W_j>u)≤2j exp(−u²/2) by conditioning before each batch. Deterministically

    x√K_j ≤ (Z_j+W_j)(1+Z_j)^(p_j/2)
           ≤ (1+W_j)(1+Z_j)^(1+p_j/2).

Thus the conditional expectation of (1+Z_j)^(−p_{j+1}) is bounded by a constant times (1+x√K_j)^(−p_{j+1}/(1+p_j/2)), using uniform moment bounds. For every q>2α, averaging (1+x√K)^(−q) gives O(K^(−α)) by summing over dyadic intervals above 1/√K. Consequently each expected width is O(1+K_j/K_{j−1}^α)=O(B) after the initial ceil(B).

A wrong decision requires W_b≥Z_b. The same deterministic inequality then implies a conditional error bounded by a constant times (1+x√K_b)^(−q) for any fixed q, via moments of W_b. Hence expected mistake loss is O(L/K_b^α)=O(B). All constants may depend on b. No reliability estimate or prior density is needed by the construction beyond the exponent.

## Exact finite check

Python3.13.12 -B bounded.py reproduces second.txt. Guard stopped offline.py in the L=512 extension, preserved in first.err. The dated amendment keeps through 256. At most 750000 cells initially and 301626 including the successful replay. Inference unknown.

Uniform x and equal prior make the probability of a yes uniform on [0,1]. Given j yes among k, its posterior is Beta(j+1,k−j+1). Majority decides and the first count is uniform. With i=ceil(k/2), unconditional error is binom(2i,i)/(2·4^i), obtained by integrating the binomial tail or differencing at ties. An extra observation changes expected risk only at a tie at t=2a, by binom(2a+2,a+1)/(2·4^(a+1)) conditionally. The probability of this tie given the first count follows by sampling k of the 2a positions without replacement and dividing by the uniform initial count probability. The script checks that averaging each conditional curve recovers the unconditional error. Width at any decision is bounded by L/2 by immediate stopping, and the first width by the single-batch objective.

At L=256 even the best single batch with the same mean accuracy 3/4 costs 19.21828 under iid reliability versus 39.8125 under the mixture. The mixture optimum with two batches is 34.56372. Start with eight, add 13 on three or five yes votes and 19 on a tie, otherwise stop. At L=2 no work wins. Next determine the unlimited-feedback benchmark and identify which independence assumptions experiments must actually validate.
