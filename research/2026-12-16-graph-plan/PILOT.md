# First pilot · One review from a failing test to a product decision

[Pilot results](RESULTS.md) · [Interactive review](../2026-12-16-behavior-pilot/review.html) · 16 December 2026 UTC

[Architecture and sequence](README.md) · [Existing fixtures](../2026-12-16-graph-lab/REPLAY.md)

## Deliver one useful review

Build an on-demand research driver and a local report for one group of two to four same-base changes. The reviewer should be able to reproduce a surprising outcome, answer one question and inspect the proposed regression test. Preserve original refs and the primary working tree throughout. Use existing compare and composition capabilities where they fit.

### 1. Establish the comparison

Pin the Git base and immutable Delta IDs once. Pick a trusted, independently supplied check with a deterministic output. Start with a clean disposable checkout of the pinned base plus the expected edits. Compare the observed source manifest, modes and symlinks against a separately constructed reference before running the check. Keep the test and expected values outside the candidate's control. Treat missing, inconsistent and stale evidence explicitly.

Use the same recorded inputs and check identities for a scripted Git comparison. Resolve structural conflicts before attempting execution or label them as conflicts. Do not force a merge to produce an answer.

### 2. Ask three questions with the same driver

1. **What breaks if we remove one change?** Check the combined release and each single omission. For N changes this first pass needs N+1 candidate views. Recheck the decisive pair in fresh directories. The dashboard must show six simulated requests for ABCD and twelve for ABC under a budget of eight. Retain a harmless omission as a control. Describe this as source recomposition. Live rollback of data is a separate problem.
2. **Which additions would fix it?** Start with the failing tariff. Try each sibling, then related pairs. Check the test on the base and siblings without the tariff where needed. A group is inclusion-minimal only when every proper subset was tested and failed the same requirement. A single success is insufficient to rule out other routes. Validate the 60,001 ms example and the seven independent invoice probes. Include deletion, overfitting and import-failure controls.
3. **Which behavior do we want?** Add the proposed whole-second display and an alternative implementation that rounds locally in billing. Try examples immediately before, on and after second and minute boundaries. Group candidates by observed outputs, including the invoice and display. Among unused inputs choose one that minimizes the largest surviving set of behavior groups. Prefer the simplest example on ties. Keep equivalent implementations together. If all outputs agree, say which examples were tried and stop.

Reviewers can select a behavior, defer or reject all options. Save the question, the answer and the original checks. Offer a separate regression-test diff. Replay it against the candidates and an additional implementation prepared without exposing the held-out answers. A mismatch on unseen data should reveal the limits of the decision.

### 3. Limit the search

For the first real-task pilot, propose a limit of four changes, twelve candidate views, two executions per view and three reviewer questions per task per method. Count retries against the limit. Batch input examples into one invocation only when state is reset between them. Use the same budget and accounting for Git and Vepo. Preserve partial findings with a list of skipped cases. Never describe the unexplored remainder as passing. The exhaustive synthetic fixtures may run separately as calibration.

### 4. Test the value on real work

Choose two codebases and a small set of real tasks before inspecting their outcomes. Include a change group expected to be independent, a requirement with two plausible interpretations and a task with a real regression test. Avoid selecting only dramatic historical failures. Use a clean test environment and permissioned inputs.

Compare ordinary full-candidate review, a Git script given the same questions, and the Vepo prototype. Blind reviewers to the implementation of the preview where possible. Rotate the review order or use different reviewers to reduce learning effects. Record:

- The decision before seeing the example and the decision afterward.
- Whether an independent replay confirms the example.
- Whether a reviewer accepts the proposed test, modifies it or rejects it.
- Unhelpful warnings, missing observations, executions, reviewer effort and elapsed time.
- Work specific to Vepo and work equally feasible with Git plus scripts.

**Stop or change direction** if any wrong-tree result is presented as trustworthy. Repair the comparison first. If examples rarely affect decisions, keep the tool an opt-in diagnostic. If Git delivers the same benefit at similar effort, keep the useful workflow as a script. Consider product integration only after real cases on independent projects produce repeatable decisions that justify the added machinery.

### 5. Keep research isolated

No production code or publication in this pilot. Use the existing RentAMac instructions for remote runs. Never benchmark on the workstation. Obtain approval before creating new paid infrastructure. Use only the Vepo Google Cloud project with a small agreed budget, automatic deletion and recorded cleanup if Linux capacity is needed. Keep this pilot independent of the parallel architecture review.
