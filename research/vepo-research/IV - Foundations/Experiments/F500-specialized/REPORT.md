# How much more useful can one narrowly targeted log be?

Saved d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e36bcb405b9910984b812064d74842def917667df771ce5478195f9476477398. In F499 specialize to the normalized sum of pair products of the signs. This is the agreement direction in the unverified model. It is also the first score at x²=0 for perturbations by small common advantages. We measure directional retention. Estimating a quadratic functional unbiasedly while higher moments can vary is a separate question.

On a simple fair walk S from zero, put

    c_h = sup E Σ_{t<T} S_t² / (h E T),   1≤T≤h.

Conditional on the stopped prefix the unnormalized sum of all pair products has expectation (S_T²−T)/2. Its increments are S_t times the next sign. Orthogonality gives the numerator as its variance. Hence optimal retained information per expected reply is 2c_h/(h−1), also permitting a lottery with zero. Relative to the universal F499 optimum the asymptotic efficiency ratio is 2c, where

    c = sup E ∫₀^τ W_t² dt / E τ,    0≤τ≤1, E τ>0,
    2/3 < c ≤ 1−1/(6+2√6) < .909.

Here W is standard Brownian motion, and all suprema are over stopping times. This is a finite-horizon reward-rate index, related to the [finite-horizon Gittins formulation](https://arxiv.org/abs/1511.06014). Neither repeated use on correlated tasks nor variance optimality across all accuracy laws follows.

## Passage to Brownian stopping

For the lower limit, fix any Brownian stop of positive mean. Round it up to a deterministic finite grid (force at least the first step). Bounded convergence with integrable maximum controls both expectations. Approximate each grid decision in probability by a continuity set determined by finitely many earlier or current sampled Brownian values. This uses generation of the filtration by rational-time values and approximation of Borel sets under finite Gaussian measures. A union bound controls any changed decision. The scaled simple walk then realizes the same rule up to vanishing error in law by functional convergence, with rounding down to integer sample times. Uniform fourth-moment maximal bounds give convergence of the expected integrals represented by Riemann sums. Sending the approximations to zero proves liminf c_h≥c.

For the upper limit embed each step by the next Brownian displacement ±1/√h. Waiting times are independent copies of the exit time from [−1,1] divided by h. Undilated times have mean one by the square martingale and exponential tails by the uniform probability of leaving within the next unit. By the strong Markov property, conditional on S_t, the expected Brownian integral over the step equals (S_t²+1/6)/h² by symmetry and the fourth-power martingale. The embedded stop therefore has mean E T/h and integral expectation (E Σ S_t²+E T/6)/h².

Truncate at 1+ε. The probability even the full h steps exceed this time is exponentially small by exponential moments. Until that full stop the path is bounded by √h+1 and the total duration has uniformly bounded second moment. Hence truncation costs o(1/h) in expected integral, negligible even when E T=1. By scaling the truncated integral is bounded in expectation by (1+ε)c E T/h. Let ε decrease to zero. This proves convergence without an assumption that optimal rules spend a macroscopic fraction of the budget.

## Bounds

Write I for the Brownian expected integral and M=E τ². Itô's formula gives E W_τ⁴=6I and E τ W_τ²=I+M/2. Since τ≤1 this last quantity is ≤E τ. Also (I+M/2)²≤6IM by Cauchy–Schwarz, so I/M≤(5+2√6)/2. Combining gives the stated upper bound.

For the first-return-or-horizon rule the survival probability q_t is binom(2j,j)/4^j at t=2j or 2j+1 by reflection. The expected square sum at time t on surviving paths is the expected duration through t by optional stopping at zero or t. Consequently the total expected duration is asymptotic to 2√(2/π)√h and reward divided by h times duration tends to 2/3.

Sol quadratic500 supplied a strict improvement. With n=floor(h/100), at h−n stop surviving paths whose absolute margin is in [2√n,3√n]. This event has probability Θ(h^(−1/2)) by the ballot formula giving positive endpoint mass s P(S_t=s)/t at t=h−n and the central local binomial estimate. Returning to zero during the remaining n steps has probability at most 1/4 by the maximal inequality. The modification therefore saves at least 3n/4 expected steps conditional on this event. The lost expected reward is at most 9.5 n² by comparison with the unrestricted walk. Thus net reward at charge 2h/3 improves by Ω(h^(3/2)), a fixed positive ratio gain.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Integer Bellman recursion with bisection on a grid of denominator 65536 certifies the ratio at each selected h through 192. At 192 it lies between 0.6971130 and 0.6971283 while first return gives about 0.66233. These finite values do not bound the limit from below without additional work. Charged 1233694 cells including replay. Inference unknown. Next ask whether this advantage survives unbiasedness under arbitrary mixtures.
