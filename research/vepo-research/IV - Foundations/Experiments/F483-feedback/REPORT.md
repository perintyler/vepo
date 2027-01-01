# What one feedback point buys

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5fc337cec839a2ec2e8a12e40895c855dbfd86cec97ad0e78e8a631b112649f3. Use F482 including the interior prior, conditional independence, fixed θ in (1/2,1), gU>gV+q and the unit price. Count forecasts and expected regret over the world-specific finite optimum. At most two synchronous batches are allowed. Set T=2 ln n, λ=ln(θ/(1−θ)), D=(2θ−1)λ, σ²=4θ(1−θ)λ², I=−ln(2√(θ(1−θ))). The optimal excess is

    T/D + (1+o(1)) B,    B=σ√(T ln T)/D^(3/2).

The same expansion holds for any minimizing deterministic first width. This is a symmetric special case of the first-order multistage problem studied by [Lorden](https://doi.org/10.1214/aos/1176346064). [Bartroff](https://jaybartroff.com/research/simple_AOS.pdf) analyzes second order with stage prices and a variable number of stages. Here a hard cap forces a specific final batch cost. The claims concern this model without a priority claim.

## Proof

By F482, sandwich the objective by expected sample size plus constants times exp(T) times Bayes error. The same proof works for either constant. Independent randomization is unnecessary by conditioning on its seed. Write s for absolute posterior log odds and k for the first size.

Take k rounded up from T/D+(1+ε)B for fixed ε>0. Stop on s≥T, otherwise use a fresh ceil(2T/I) observations. The conditional scaled error is bounded on stopping, and the fresh majority test alone gives error at most exp(−2T) on continuation. Under either world the true signed posterior log odds start at O(1) and have independent increments ±λ of mean D. A lower tail at (1+ε+o(1))√ln T standard deviations has probability at most T^(−(1+ε)²/2+o(1)) by expanding the binomial divergence to second order. Expected continuation cost is o(B).

For the converse take any subsequential limit α of k/T with cost at most the upper bound, hence α≤1/D. If α<1/D then s=αDT+o(T) with high probability. The conditional error after m more observations is at least the smaller posterior weight times the sum of the overlapping probabilities of the two fresh distributions. By F482 this is at least a constant times exp(−s−Im)/√(1+m). Thus m/T ≥ (1−αD)/I−o(1) with high probability, since any fixed shortfall on typical histories costs exponentially much. The resulting leading lower bound α+(1−αD)/I exceeds 1/D because I<D. Hence k/T tends to 1/D.

Sol feedback483's stronger bound at the last decision is useful. Under the less likely world let Z be the new log likelihood increment in favor of the current leader. The conditional error is E min(1,exp(s+Z))/(1+exp(s)). Restrict to Z≥−mD−2σ√m with probability at least 3/4 to obtain

    error ≥ (3/8) exp(−max(s,mD+2σ√m)).

When s≤T−4 ln T the conditional cost is therefore Ω(T), whether m≥T/(2D) or smaller. If k≤T/D, this event has probability at least 1/2−o(1) by the central limit theorem and concentration on the correct side. This contradicts the leading bound. For T/D<k≤T/D+(1−ε)B with 0<ε<1 the event has probability at least T^(−(1−ε)²/2+o(1)). Indeed take a window of √(k/ln T) consecutive attainable values immediately below T−4 ln T on the true side. Stirling gives a factor of order k^(−1/2) per point times the same exponential estimate by Taylor expansion, and the number of points cancels this polynomial factor up to logarithms. The expected continuation cost now dominates B. Taking ε to zero gives both conclusions.

## Exact comparison

Python3.13.12 -B offline.py reproduces first.txt, 943096 charged cells including replay. This checks the symmetric testing surrogate with unit error coefficient, p=1/2 and θ=3/4. h denotes log₂ n. Columns give h, optimal single width and cost, optimal initial width and two-stage cost, continuation probability and normalized surcharge. The finite search is exhaustive because ignoring the posterior gives a common upper bound strictly smaller than the checked cap. One more vote changes Bayes risk only at a tie. At h=0 no work wins. At h=32 the single width is 273, while starting at 99 and continuing on 6.14% of cases lowers cost from 279.72 to 108.96. The normalized surcharge is 0.9304. Inference unknown. Next test a hierarchy of hard feedback caps.
