# Test a saved experiment against ordinary Git

16 December 2026 · Proposed, no new measurements · [Interactive example](explore.html) · [Design notes](README.md)

**First question.** An optimization changed. Can a developer find the smallest combination that improves a real workflow while preserving its correctness, with less work than a Git script?

## Study A · Benchmark a moving set of optimizations

1. Choose three independently switchable edits on a common base with the developer. A candidate could include prewarming, index reuse and a capture implementation. Keep the same required correctness checks on all versions. Reject overlapping alternatives as incompatible unless a reviewed resolution exists. Freeze the exact edit selections, prerequisites and source hashes. Store the query separately from the pinned results of each run.
2. Define the outcome before timing. For a 16-task, two-active-directory workload, a candidate must restore the intended files, staging and dependency state, pass preserved-timestamp and cross-task checks, and return the correct first search. Measure time from leaving the active task through that result. Track time spent preparing the experiment, CPU, cache state and disk separately. Declare the minimum improvement worth adopting up front.
3. Build the eight possible source combinations if feasible. Use the same immutable harness, workload, toolchain, fresh writable identities and equivalent cache budgets for both Vepo and Git. Record conflicts, missing checks, flaky attempts and failures explicitly. Verify the source, executable and test identities independently. A wrong-tree run stops the comparison.
4. Replace one optimization, preserve the first study and resolve a new one. Four combinations may still match. First compare each tool's ability to locate prior observations, identify changed states and plan only the missing comparisons. Show the historical evidence immediately. Measure the overhead of tag maintenance and reconstruction.
5. For elapsed-time claims, remeasure both arms in randomized paired blocks under equivalent cache conditions and load. Preserve all samples and order, report paired differences and uncertainty, and repeat promising comparisons on fresh confirmation runs. Separate the benefit of each change from its conditional benefit with the other two present. A faster incomplete result is ineligible.
6. Rank pending experiments by the decision they could change, how many unresolved comparisons they complete and their cost. A missing deterministic result and a noisy timing require different responses. Surface completion time for the first useful answer and for fresh confirmation separately. Treat any unobserved combinations as open. No automatic CI skipping.

**Decision.** Stop if Git plus a small script can answer the same question as reliably with similar effort, history misses key states or the index encourages unsafe reuse. Preserve the report even if the product idea fails.

## Study B · Split one real PR without breaking the plan

Choose a consented 6–10 ticket plan with three agents, a midstream split, a changed acceptance criterion and a moving parent. Compare ordinary tracker, Git range-diff and CI with the same inputs plus the proposed history view. Include an innocuous restack, a stranded test, a failing intermediate with a green final version, and an expired snapshot. Label linked and uncertain edits explicitly.

Ask reviewers what can land separately, which decisions need reopening and which work could stop. Rotate cases so a reviewer sees each case once. Compare correctness against independent reproduction and maintainer decisions. Count false reassurance, missed blockers, active review minutes, checked evidence records, extra CI runs and annotation time. Reject a recommendation that calls an untested or wrong state ready. Keep review scope distinct from atomic landing and deployment order.

## Execution boundary

These are prospective studies. Use the [existing RentAMac rules](../rentamac/README.md) for remote runs. No workstation benchmarks. If Linux capacity is needed, obtain approval for a small $5–10 budget in the Vepo project with automatic deletion and cleanup records. No CI settings, publishing permissions or production behavior change as part of this document.
