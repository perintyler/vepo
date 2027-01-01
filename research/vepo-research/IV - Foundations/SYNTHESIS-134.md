# Buying evidence of independence

Continuation of [the robust tree analysis](SYNTHESIS-128.md). If calibrated joint laws are unavailable, which measurements are worth buying? The results distinguish an exact marginal distribution from an individual observation. Each tested binary outcome is a hit or a failure. No claim that real syntax results have any particular distribution.

## Given laws

For n fair branches with m certified independent pairs, the best design is to certify a largest affordable clique. With t vertices in it the greatest possible all-failure probability is 1/(t+1) for t odd and 1/(t+2) for t even. A fixed graph is governed by the cut polytope of its suspension. Two triangle-free graphs on 16 vertices with 40 calibrated pairs each give different answers, 1/4 and 9/38. [F129](Experiments/F129-graph/REPORT.md)

With m groups of at most k branches each calibrated to within total variation δ of uniform, the best guarantee has order max{δ, m^−1/2, n^−floor(k/2)} for fixed k≥2. Orthogonal character certificates have an additional sharp size limitation via set compression. [F130](Experiments/F130-scopes/REPORT.md)

## Given observations

Test independent uniform n-bit trials against an unknown iid trial law with all-failure probability ≥ε and fair marginals. With a fixed limit of k reads in each trial, choosing uniformly random coordinates and retaining only the count is minimax. A finite Hellinger affinity program gives trial requirements up to universal constants. With reads transferable between trials, stopping at the first hit saves a logarithmic factor in total work. [F131](Experiments/F131-trials/REPORT.md)

With at most R global batches and q=2^−n<ε tending to zero, the least hard budget at both errors ≤1/4 is asymptotic to

    D_R(ceil(log₂(1/ε))) · λ(q/ε)/ε.

D_R is the least expected work to evaluate the all-failure event on fair bits with R rounds, approximately the result of R−1 successive binary logarithms applied to the argument and clipped at one. λ(r) is the exposure giving the same minimax error between Poisson means rλ and λ. λ(0)=ln 3. Near the null λ(r) grows as 4Φ^−1(3/4)²/(1−r)². The lower bound converts arbitrary adaptive schedules into tests on the few trial prefixes still unresolved at a deep cut. [F132](Experiments/F132-rounds/REPORT.md), [F133](Experiments/F133-limit/REPORT.md). A correction to the mixture weight enforces the alternative promise after restoring fair marginals.

## From theory to a saved inspection

[inspection.py](Experiments/F134-inspect/INSPECTION.md) computes exact finite error under this null and a larger alternative class. It minimizes the read cap for deterministic count thresholds with prospective overflow rejection and small common partitions. Even two trials of three bits can require different partitions to optimize expected work and hard cap. Its native replay performed four path reads on two saved revisions. The files were shared, making this a transport check only. The statistical results require fresh trial draws.

Saved at afd57346585a7f7d438cf0dea77081a11b0d1fe78a60a3707ff804627da271ed. [Verifier](verify-through134.py) with --recent and [receipt](verify-through134.log) checked 127 continuation freezes, 305 ledger entries, 17 seals, 16 releases, 101 immutable paths and seven selected replays. Direct suite 137 passed. Saved syntax on 68 Python paths and documentation example passed. Configured checks ran Rust formatting only. Next quantify how shared work and shared environments alter the value of observations.
