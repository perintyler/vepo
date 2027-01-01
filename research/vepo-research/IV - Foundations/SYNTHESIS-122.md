# Feedback, sharing and the probability of delivery

Continuation of [the shared-prefix model](SYNTHESIS-111.md). Each new arc survives independently with probability exp(−length). A failed state invalidates all descendants. At the end of each wave, checks reveal which proposed states are usable. Later waves may build on a verified state. Work is charged for all generated arcs plus τ per check. In this model the deepest verified progress is sufficient for further planning. These are strong assumptions about both generation and verification.

## A fixed number of waves

To reach a distant target T with m waves, work of order exp(T/m) is necessary and sufficient. If independent components each target one checkpoint depth, define z=(κ_τ B/m)^m exp(−T), with B the total hard budget and κ_τ the priced terminal rate constant. Success tends to the Gamma CDF with shape m evaluated at (m!z)^(1/m). Equal work per wave and a menu of depths attain this value. Picking just one depth for the whole wave loses. [F112](Experiments/F112-waves/REPORT.md)

When different checkpoint depths may share arcs, this formula becomes a lower bound. A free penultimate check can salvage a failed terminal pair. [F113](Experiments/F113-mixed/REPORT.md) proves strict improvement for two waves and a finite approximation for the true limit. At positive prices, making one terminal arc longer and its sibling shorter preserves work and check count while changing the distribution of verified fallback depths. [F114](Experiments/F114-priced/REPORT.md)

The high-price gain in each wave depends on how a forced distribution of desired depths is coupled into trees. At each fork, sum exp(minimum mark) across pairs separated by the fork and take the logarithm. The tree minimizing the sum of these logarithms can be unbalanced even for eight leaves. The limiting minimum per leaf J(θ) is computable for exponential marks of mean θ. [F115](Experiments/F115-coupling/REPORT.md)

* [F116](Experiments/F116-price/REPORT.md) derives the exact first correction at two waves. After taking the long-target limit the gain in probability is asymptotic to z exp(−√(2z)) times (ln 4 + 1/2 − J(1/2)) / τ.
* [F117](Experiments/F117-many/REPORT.md) shows that at fixed target success probability, the fractional work saved has leading coefficient equal to the sum of ln 4 + θ − J(θ) for θ=(j−1)/j, j=2,...,m, divided by mτ. These are successive limits.

## Many waves under a pathwise budget

Give m waves total budget mc and require progress mv. The speed boundary is the upper concave envelope in cost of expected one-wave progress. Above it even feedback cannot improve the optimal exponential rate of success over fixed action frequencies. [F118](Experiments/F118-speed/REPORT.md)

If feedback is abundant, order checkpoints shortest first and assign each the path length not yet assigned. Executing these lengths in separate waves improves exponential moments in both relevant directions while preserving work and number of checks. This does not order the probabilities at individual finite thresholds. For c≤τ, the failure exponent below the speed boundary can be attained to arbitrary precision by repeating one path length with idle padding. [F119](Experiments/F119-cheap/REPORT.md)

With scarce feedback the failure exponent can strictly improve by reacting to early progress. On a three-action menu with idle, the best fixed schedule has exponent below 0.01215 and a single choice of continuation achieves above 0.01240. [F120](Experiments/F120-feedback/REPORT.md) This is an explicit restricted menu. [F121](Experiments/F121-game/REPORT.md) gives the exact limiting failure exponent also for unrestricted forests with paid verification. An opponent buys modified response means using relative entropy. Grouping successive occurrences of the same action bounds the error of a finite game.

## Vepo implementation and limits

[The feedback controller](Experiments/F122-witness/WAVE_GAME.md) uses exact rational moments, integer inequalities and a geometric mean of two continuation bounds. On the example it certifies exponent above 0.01244611. A three-wave native replay checked two paths on each of three saved Deltas. Distinct IDs do not imply independent progress. Syntax can be repaired, whereas the probability model assumes inherited failure persists. The runner separates its assumed failure bound from the observed wave receipts.

Saved ID ec0da98270792ca23d7af507f3e9e378f4e187f88da8d556c25332dbd8205034. [Verifier](verify-through122.py) with --recent and [receipt](verify-through122.log) checked 115 continuation freezes, 278 ledger entries, 17 seals, 16 releases, 95 immutable paths and 13 recent replays. The F114 first estimate omitted part of the tangent intercept and was corrected. F118 retained a failed counter invocation and F122 retained a vacuous-bound idle selection before adding an active fallback. All 125 Python tests, 64 syntax paths and the example passed. Configured checks ran formatting only.

Next investigate which dependence assumptions are needed for a valid delivery guarantee.
