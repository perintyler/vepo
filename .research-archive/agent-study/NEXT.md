# Next experiment · Can earlier evidence improve a new patch?

**Goal.** Show that an agent using experimental evidence from earlier tasks solves more previously unseen tasks in the same repository than an equally capable agent with the same context, time and compute budgets. Keep the broader target of twice as many independently verified solutions per model dollar as a conventional agent, without a lower success count.

## Why start with dependency selection?

In the [iterator experiment](controlled/streams/RESULTS.md), both public alternatives for one issue missed validation performed by a helper. In a targeted rerun all four agents shown that helper passed, and all four without it failed. The example was selected after grading. It motivates a new test. It does not establish an effect on unseen callers. Choosing checks from past failures made no improvement over random checks.

## Proposed design

1. Freeze new tasks on callers whose helpers occurred in earlier tasks. Include unrelated callers to measure wasted context. Keep the known iterator example out of the score. Have independent reviewers prepare hidden tests and performance thresholds before proposal generation.
2. Compare a compact excerpt, an excerpt expanded using static calls, and an excerpt selected using earlier behavioral observations. Give all three the same token allowance, model, number of alternatives and worker limits. Keep a conventional shell baseline and a matched Git execution control.
3. Randomize task order within repository. Reset history across repetitions. Record what was available before each proposal. Charge for discovering and maintaining evidence. Measure cold starts separately.
4. Score the actual final file in a fresh environment. Report verified solutions per dollar, elapsed time, worker seconds, failures, abstentions, selected dependencies, evidence hits and redundant checks. Include all failed attempts and state any missing prices. Resample by task, keeping repetitions together.
5. Treat an increase over the static control that persists on held-out callers and grows with prior exposure as evidence for useful memory. If the static approach ties, prefer the simpler retrieval scheme. A hit count alone cannot answer the question.

## Fit with Vepo

* Keep one immutable record per attempt, including source and dependency digests, revision, check identity, environment, timing, result and parent evidence. Distinguish a comparison that was skipped from one that passed. Earlier observations can guide selection. Acceptance needs current verification.
* Use the [existing computation service](../../docs/SHARED_COMPUTATION.md) for shared execution and revision-bound results. The [syntax trace](../shared-feedback/README.md) avoided 50 of 102 fresh parses on 27 streamed requests. This is evidence for reuse of identical work. The syntax cache cannot certify program behavior.
* A proposed watcher can reconcile the latest saved revisions. It may skip intermediate saves, and an interrupted process can lose the current view. Append an attempt to the study ledger at submission and reconcile terminal results by immutable identity. Never infer the full history from the latest status. A draft change inventory can suggest paths to inspect. Confirm the bytes and pinned revision before reusing anything.
* Keep expensive search optional. In the [queue benchmark](../../docs/benchmarks/2026-12-15-queue/README.md), rescue retained two more changes at the cost of 17 extra tests and about 51 seconds per round. Measure whether the extra work pays for itself on each workload.

The watcher and draft inventory are prospective integrations. This study runs without either. Keep the append-only telemetry readable by agents and separate from raw private transcripts.
