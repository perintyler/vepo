# Research design

**Can a team test more alternatives and integrate more correct changes with a fixed execution budget?** Vepo stores each proposal as a Delta with immutable revisions. A Slot is a working directory for running checks. We can vary the number of proposals while keeping the number of Slots fixed.

## Start with a falsifiable case

Give two authors two alternatives each. Combine one choice per author in all four ways. Make one pair fail a named test that each member passes alone. Change one author's first alternative while checks are running.

- The failing pair should be reported as an interaction. Check the base and both individual changes before attributing a failure.
- Hold the target, environment and check fixed. Only two combinations need fresh results. A stale pass for either invalidates the run.
- Change the target or an input to the check. Compare every reused result with a fresh run in isolation.

The [integration fixtures](../examples/integration/README.md) exercise combinations, edits in flight and restarts. The [subset search guide](../docs/EXPERIMENT.md) explains how to distinguish a minimal failing set from a partial search.

## Separate the effects

| Hypothesis | Controlled comparison | Evidence against it |
|---|---|---|
| Deltas reduce the cost of keeping alternatives open. | Increase candidate count at fixed worker count. Compare with tuned, pooled Git worktrees. Include warm caches. | Physical storage and setup time grow as fast as the control. |
| [Shared computation](../docs/SHARED_COMPUTATION.md) avoids redundant execution safely. | Replay the same revision stream with reuse enabled and disabled. Alter a dependency without changing its timestamp. | No reduction in CPU time, or a single disagreement with fresh execution. |
| Automatic integration reduces coordination. | Replay identical saves through explicit and automatic scheduling with the same Vepo pool, cache and checks. | Neither the number of required decisions nor the time from save to correct feedback falls. |
| The engine improves agent productivity. | Give agents equivalent context, patch formats, task order and model budgets under Vepo and Git. | The advantage disappears when both controllers receive the same information. |

## Evaluate a run

Follow the [comparison rules](../GOAL.md). Include a plain checkout and the strongest applicable alternatives. Pair runs on the same machine, alternate tool order and separate cold from warm results. Repeat on real repositories on Linux and macOS.

Record the base commit, ordered input IDs, grouping, tool versions, worker limits and check environment. Independently compare final trees including file modes and [confirm which tests ran](../docs/REVIEW.md). A diagnostic pass alone cannot authorize publication.

Count each independently verified task once. Report tasks per elapsed hour, per CPU-hour and per model dollar separately. Include the cost of failures and timeouts. Publish raw samples, uncertainty, missing coverage and losses alongside wins. See the [benchmark guide](../docs/BENCHMARKS.md) for measured results and their limits.

## Reproduce an earlier study

The [research archive](../.research-archive/) preserves earlier reports, code and data together. For commands printed in those reports, substitute `.research-archive/` for the original `research/` prefix. To recover the original paths and companion code in a fresh directory, run the following from a clone with the original commit.

```sh
study=$(mktemp -d)
git archive 74938c7c9a6c44dec1f851a5a6eb3fbc2175c6e8 | tar -x -C "$study"
```
