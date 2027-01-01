# What another wave of investigations can reveal

Follow-up to [the synthesis through F77](SYNTHESIS-77.md). The useful work from a group of investigations depends on which observations can be combined, which follow-up questions are available, and whether discovering information serves the actual decision.

## Several counters per job

Each job reports some counters with a fixed unknown offset per counter. When selecting k jobs, a pair can reveal a contrast that neither endpoint could reveal alone. Arbitrary missing counters already express densest k-subgraph through one counter per edge. If on every restricted menu a planar graph can connect all reporters within each counter, one can approximate maximum identifiable rank within a factor 1−1/e−ε for fixed ε. Intervals suffice. A maximum coverage example limits this guarantee even when every counter is available everywhere. [F78](Experiments/F78-ranges/REPORT.md)

For arbitrary linear labels, connecting each reporter range within small packages is exactly what permits reconstruction for every label assignment. A fractional version asks how strongly every partition of the reporters is crossed. The corresponding linear program gives the sharp worst ratio of global dimension to best dimension per package cost with counter replication. [F79](Experiments/F79-fractional/REPORT.md)

The same price holds for total Shannon entropy whenever pairwise comparisons determine the third comparison through a common reporter, allowing arbitrary dependence and finite alphabet size. The argument constructs a chain of weighted partitions dominated by the information function with equality on the whole set. Asking only about one target can defeat this guarantee completely. [F80](Experiments/F80-entropy/REPORT.md)

## How feedback changes the answer

Finite state with known prior, deterministic binary jobs, at most k on each path. Let B_r be maximum reply entropy in r waves and B₁ its fixed-batch counterpart. Logs below are base two. Put L=log k and D=log L. The following are worst-case common-instance ratios with no bound on planning time.

| Comparison | Supremum up to the indicated error |
|---|---|
| Two waves versus one | k/(L+log₂(e ln 2)+o(1)) |
| Three or more versus one | k/(D+log D+O(1)) |
| r versus r−1 for each fixed r≥2 | k/((r−1)L+(r−2)D+O_r(1)) |

The balanced threshold example yields order k/L. A rare-exit construction overturns that prediction with three waves. A potential on subtree mass and remaining depth controls the second term even on arbitrarily skewed priors. [F81](Experiments/F81-adaptive/REPORT.md) [F82](Experiments/F82-waves/REPORT.md). Comparing consecutive depths on a common instance requires accounting for tests that can be run early on alternative branches. Sparse encodings make those shortcuts expensive. [F83](Experiments/F83-three/REPORT.md) [F84](Experiments/F84-depth/REPORT.md). These constants need not be uniform at growing r.

## A finite job inventory

With only k² distinct available jobs the maximum adaptive-to-fixed ratio becomes (k/L)(D−2 log D+O(1)). [F85](Experiments/F85-inventory/REPORT.md). For n≥k jobs and λ=k²/n it is asymptotic to

    k max{1/(L+λ), g},        Dg=log₂(1+2^(−λ L g)).

Three waves suffice to attain the leading curve. [F86](Experiments/F86-transition/REPORT.md). It initially grows like n/k, stays near k/L across an intermediate range, and eventually approaches k/D. A fixed planner can start with high-contribution tests in the adaptive tree, use conditional entropy to reduce remaining marginal uncertainty, then sample jobs to catch surprising responses. This proof assumes the optimal tree is available for analysis. It provides no efficient method to compute that tree.

## A private Vepo planner

[F87 information.py](Experiments/F87-information/INFORMATION.md) uses exact products of integer masses to select batches on small hypothesis tables. It can optimize information about a specified label even when every job in isolation has zero information about that label. It breaks ties by expected jobs. On the frozen six-proposal panel with clean or one fault and uniform weights, named syntax labels identified all modeled states in two targets. With two waves the expected count fell to 11/7. Binary projections needed four fixed or three adaptive targets. Prior support is critical. A compatible second fault can silently survive an inference based on the one-fault model.

## Verification

Saved Delta edfb7221018d737745f1cac1199df645856f157526145e27503819c57d888435. [Verifier](verify-through87.py) with --recent and [receipt](verify-through87.log) confirm 80 continuation freezes, 200 ledger entries, 17 seals, 16 releases, 80 immutable paths and ten recent replays. F83's initial grid stopped under its guard and the reduced retry is the recorded replay. F87's initial experimental counter failed to increment. Its audited and corrected rerun is used. Scoped configured checks selected formatting only. All 98 direct Python tests and the latest example passed. The syntax comparison uses historical logged outcomes. No fresh native trial, timing or inference estimate.
