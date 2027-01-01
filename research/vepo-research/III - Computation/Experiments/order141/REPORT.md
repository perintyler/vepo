# Compiling private request histories into shared calls

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed clean 2bb27f6 binary b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Same quiescent private missing-object protocol as waves140. Independent rows have eight distinct malformed Go replacements each, need all eight singletons and both full orders, and use hazard139's expected-position policy with at most two successful row appearances. Paths are ordered by index, fresh before certified pending. One physical call accepts an ordered list common to all selected rows. Retain the exact list history of each row. Cost here counts requests with full transport accounting.

## Compilation and limits

[Wong et al., Faster Variational Execution with Transparent Bytecode Transformation, §4.3](https://chupanw.github.io/vbc/varexc-extended.pdf) give optimal sharing for acyclic control flow. Apply that insight to a quotient by exact path list across distinct adaptive policy states. Explore from the all-fresh state. Follow the success and every possible first failed fresh position, memoizing (fresh suffix, pending tuple, remaining budget). Register the incoming edge even on repeated states. This symbolically covers the 256 masks without independently walking each full trace. Each transition is possible under a suitable continuation, since unqueried statuses are arbitrary and pending are healthy. The graph is built before execution.

In a DAG, pop the least topological ready label, serve all rows there, then enqueue each new successor. The minimum priority strictly increases, so each realized list is served exactly once. Row-local observations in the fixed epoch preserve histories by induction. Conversely each distinct ordered list requires a call under this contract. A cycle in the union forces a repeat on some sufficiently large mixed snapshot, by supplying a witness row for each edge. This criterion is a direct specialization of trace alignment. The experimental contribution is the derived control graph and measurable effect in a real report stream. Exponential compilation is a serious limitation.

## Results

Two serial private fixtures agreed. Compilation at eight paths visited 149 states with 200 decisions, 96 nodes and 175 edges plus the 66-state, 169-action planner. Seed 140 covers every mask exactly once across 32 eight-row snapshots. Within each, samples are without replacement. Totals per run follow.

| client | calls | row appearances | positions | attempted prefix | sent bytes | received bytes |
|---|---:|---:|---:|---:|---:|---:|
| unrestricted singleton |256|2048|2048|2048|145920|596705|
| two blocks |788|1504|4352|2816|140595|568061|
| independent optimized |1503|1503|3774|2480|176784|621560|
| waves |884|1503|3774|2480|144826|575135|
| rank |835|1503|3774|2480|142456|571460|
| compiled |697|1503|3774|2480|136554|561110|

All optimized histories agreed. Uniform portion alone had 1024 missing replies and 64 actual parses per client. The compiler reduces framing and submissions relative to two blocks, with the same parse count. Singletons use fewer calls and positions at the expense of the success cap. On distinct single losses blocks beat compiled 11 vs 12 requests and 88 vs 90 positions. All clients matched 2880 individual reference destinations per run including four controls and rotating cold checks. Prefix attempts are logical. Costs omit planning CPU, heap maintenance, latency and assembly.

The separate sweep through p=14, k≤min(7,p) visited 65355 states with 79329 decisions. Acyclic for k=1,2 in this range. The exact optimizer at p=5,k=3 has the zero-indexed cycle (3,4) → (3) → (4,1) → (1) → (2) → (3,4). Sol independently supplied a distinct count-policy counterexample and a polynomial fallback using fresh suffix order, including the pending-only tie. Next question is whether a different optimal tie rule or handling pending calls separately allows efficient near-optimal batching for all budgets.

Python 3.13.12. Run python3.13 -B sweep.py and in private disposable roots run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L. Repeat in a second private root and use python3.13 -B check.py payload1.json payload2.json. Each run used 141 launches, 5662 requests, 31352 positions across all controls and 594 verified object withdrawals and restorations.
Evidence manifest SHA-256 75cefb06c6cc0a73bfa67c0b56d9655c6cff3111d5a78559ef019ef70a940614.
