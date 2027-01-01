# Weighted route work and critical path

Use DEPTHROUTE with nonnegative integer job durations. Work is the sum of durations and span the maximum weight of a chain of overlapping consecutive jobs in route order, allowing skipped jobs. This is an abstract parallel execution with unlimited processors. It ignores contention within tree indexes and assumes serial execution inside each transaction.

## Safe erasure by a suffix upper bound

For each reachable future job e store A(e), the largest finish time seen on its files. Let K(e) be the largest weight of a chain starting at e over all remaining paths to the target after filtering arcs outside the allowed files. Include the weight of e. It suffices to take its weight plus the largest K of any reachable later job overlapping e, or zero additional weight. The possible gap between those jobs is harmless. This extends the [max-plus dynamics](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3) of DEPTHROUTE.

For any particular suffix, replace K by the suffix's own chain lengths L. Final height is the maximum of prefix height H and all A(e)+L(e) for suffix jobs. This follows by expanding the recurrence or splitting a longest chain at the first suffix job. When A(e)+K(e) ≤ H, forgetting that entry cannot lower the resulting maximum. Repeat after each update, reading absent entries as zero. Composition preserves all final heights by induction on the number of erasures. Individual job finish times can be understated. Comparing the stored profiles pointwise is sufficient for dominance because each represents the true final height function when the remaining suffix is evaluated without further erasures. Componentwise dominance need not be preserved literally after separate trimming.

## Concrete model and negative result

Use git_replay.Index.serial's logical operations. Every edit checks a guard and writes. An insertion also checks each strict ancestor. Each insertion and deletion updates every prefix count including the path itself. Count all of these operations equally. The input snapshots make costs static. Verify each prediction against actual counter deltas while replaying the chosen path from empty.

Run python3.13 -B -m unittest test_opspan. The DEPTHROUTE family with duration draws in [0,8] using seed 246 gave 18,992 queries and 58,010 literal paths. Both trimmed and untrimmed frontiers agreed with the oracle. Multiple Pareto points occurred in 603 queries.

On d6036f206787580a4b0f6d8548b43e1579589ecf the forward attempts **both exhausted** the one-million comparison allowance. A pilot reporting bug then assumed at least one search had returned. Fixed reporting and reversed the DAG. Reversing an overlap chain preserves weight, so the same route objective can be optimized from the other end, still charging the original forward costs. Both reverse attempts also capped. These caps are based on charging twice the current row size per attempted insertion. They do not prove a lower bound on runtime.

| measured route | transactions | edits | index work | logical span |
| --- | ---: | ---: | ---: | ---: |
| first parent | 249 | 1756 | 6318 | 5036 |
| unit minimum edits | 187 | 1476 | 5758 | 4792 |
| unit minimum depth | 191 | 1492 | 5790 | 4762 |

These are feasible controls only. The latter two reduce work by 560 and 528 operations respectively. Actual executions agreed on all guards, final tree and composed partial plan. Executing that already fused plan once with Index.execute took 3,635 counted operations including 425 writes. This separate control permits synthesized transactions and excludes compilation. None of the work counts are native timings.

An upper bound on remaining work is insufficient to tame this instance. Another approach is to remove delays masked by **unavoidable** later processing, using lower bounds on earliest possible release.

Sun Dec 20 02:07:36 UTC 2026 parent 2c5aa06ef1e0a944ef72a4de6a4eb14aee34f29437657e5cfe25eb8c42d8b265 new 98ec994af5e98ab5621dbb86f35c8eb3f6bacab4a541909ee04c33a96b45d666 op 3523. Clean CLI MCP 2bb27f6. Verified 661 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 684 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol span_review checked erasure. Both directions capped with and without trimming. Forward postprocessing failure retained. No weighted optimum claimed. Next a lower bound on starts.

Evidence manifest SHA-256 d33539aebc66eea4d9c9ef4b56c79926715db9e2161f18dd02f7575a4aa7e7c7.
