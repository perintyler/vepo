# Which change would have changed the outcome?

Research agenda for Vepo • 15 December 2026

The aim is to help someone make a decision using the smallest reproducible comparison we can find, while leaving ongoing work untouched. The value to measure is time to a correct, explainable decision at a given compute budget. A quiet history with no observed failure offers little evidence by itself.

## Start with two correct-looking patches

A team has two pagination fixes. Both pass every known check. An importer is about to start sending records that share a timestamp. Imagine the first page ends at record 40 and record 41 has the same timestamp. A cursor using only time silently skips 41. A cursor using time and ID includes it. Reducing that disagreement to a two-record example turns a vague review question into a product decision. Should every record that was present at the beginning appear exactly once?

Vepo already records the [test and implementation for each comparison](https://github.com/perintyler/vepo/blob/5510c5e/crates/vepo-core/src/interface.rs#L643). The proposed addition would compare observable behavior across two candidates using a common input, shrink the input while the disagreement persists, and present both answers. A maintainer or independently established requirement supplies the expected result. After that decision, keep the example as a regression test Delta. Both patches may share the same mistake, and some disagreements describe equally valid behavior.

**Pilot.** Freeze 30 historical tasks with two passing candidates each before revealing their acceptance tests. Use identical time and execution budgets for comparison-guided exploration and ordinary randomized input generation. Include tasks where both implementations are valid. Hide method and author when asking maintainers to grade the examples. Track how often each approach reveals a withheld requirement, the rate of irrelevant prompts, total CPU time, and time to a confirmed example. Treat this small study as a pilot. Stop expanding it if extra comparisons generate questions without improving decisions.

## Try to falsify an explanation

A build passed yesterday and fails today. Two source versions and two dependency sets yield four potential observations.

| Source | Earlier dependencies | Current dependencies |
|---|---|---|
| Earlier | Passed in the original report | Run this combination |
| Current | Run this combination | Failed in the original report |

If only the current combination fails, prioritize the interaction. If both versions fail with current dependencies, investigate the dependency change. If both crossed combinations fail, multiple explanations remain possible. Reproduce the original reports under common conditions before drawing conclusions. An unsupported combination, different failure signature, or setup error is inconclusive. Preserve differences in starting state, especially cold versus warm caches.

**Pilot.** Compare adaptive selection with bisection and random selection on known regressions. Keep total Slot minutes equal, count every setup failure, and rerun the decisive pair in isolation. Grade against an independently confirmed cause. Prefer the simplest method when several reach the same decision within the same budget.

## Two longer bets

**Revisit an abandoned attempt when its blocker disappears.** A streaming parser was abandoned because its reader required seeking. Later a new reader removes that constraint. With explicit owner opt-in and a previously recorded blocker, test whether the original failure disappears while preserving the memory benefit. For 20 attempts compare trigger selection with exhaustive replay on a bounded history. Count premature notifications, missed opportunities and execution cost. Keep private recovery state local, respect expiry and deletion, and require approval before sharing an old attempt.

**Evaluate design choices against future requirements.** Freeze two historical interface designs. Give independent developers ten later feature requests, stripped of implementation details, and measure the work required on each design. Compare those results to what a replay of the actual patches predicts. The shipped design shaped those patches, so raw conflict counts can systematically favor it. Reject replay as a decision tool if it predicts the originally chosen design more reliably than it predicts blinded implementation effort.

## What can support a claim?

An execution record should identify the inputs, test source, harness and environment, relevant starting state, observed output and any uncertainty. [Vepo verdicts](https://github.com/perintyler/vepo/blob/5510c5e/crates/vepo-core/src/interface.rs#L450) already capture several of these. A successful comparison can support a narrow statement about the observed examples. It cannot decide the intended behavior, certify unseen inputs, or authorize skipping a future test.

The earlier Linux measurements cover existing logging only. They do not establish the cost of graph queries, retaining recovery state or running extra comparisons. None of the studies on this page have been run.

