# What can we learn from changes before anyone merges them?

December 15, 2026 · Seven opt-in experiments

**Make a question about several versions as cheap to express as a question about one file.** An agent should be able to ask which two failed changes work together, what breaks only when both ship, or whether yesterday's binary can read tomorrow's data. Keep the inputs as immutable Delta IDs. Allocate a Slot only for the observations that require execution. Return the smallest example a person or agent can act on.

Start at a point where the user already needs an answer. An earlier [adoption study](09-combining-adoption.md) found no retained multi-parent Deltas in three sampled stores, with important caveats about retention. A useful first feature would appear when a queue fails or an editor shows a new diagnostic. It should work even for people who never invoke `compose` themselves.

## Reproduce the findings

Run `python3 research/delta_experiments.py` from the repository with Git and Vepo on PATH. The [script](delta_experiments.py) creates local Git fixtures, keeps the Slot pools in temporary directories, and discards them on exit. It uses existing CLI commands. It does not land changes or modify the current repository.

I ran these synthetic cases on macOS with the installed Vepo 0.1.0 build reporting `0c04464, dirty`. I also examined the queue and comparison code at `68aa3e7`. The examples demonstrate behavior on small inputs. They do not measure prevalence or performance on real projects. The proposed features below are research directions.

### Seven opt-in probes

The [shared smoke test](delta_experiments.py) exercises three examples. The seven directories below contain separate regression probes, each with its own setup, command and limits. They use disposable repositories. The proposed editor and queue features described in this note remain research directions.

| Experiment | What the probe demonstrates | Limit |
|---|---|---|
| [Queue rescue](experiments/queue-rescue/README.md) | Search for a larger passing group after a failed batch | Proposal only. Every extra trial costs a check. |
| [Interaction tests](experiments/interaction-tests/README.md) | Replay one independent regression test across frozen versions | Requires an independently known expected value |
| [Type preview](experiments/type-preview/README.md) | Compare TypeScript diagnostics from virtual and on-disk programs | Fixed project manifest and TypeScript 5.9.3 |
| [Live refactors](experiments/live-refactors/README.md) | Extend a rename to a sibling’s new consumer | Direct imports only. An unreadable composition yields unknown. |
| [Review routing](experiments/review-routing/README.md) | Route corrections using parent reports and verify the complete target tree | Simple one-line Python functions |
| [Rollout paths](experiments/rollout-paths/README.md) | Find a compatible route under a stated retention window | Sampled messages and versions only |
| [Check reuse](experiments/check-reuse/README.md) | Predict repeated observations while executing every check | Instrumented runner in shadow mode |

Run all five Python probes from the repository root with Vepo, Git and Python 3.9 or newer on PATH. Use normal Python mode so assertions run.

```sh
for probe in queue-rescue interaction-tests review-routing rollout-paths check-reuse
do
    python3 -B "research/experiments/$probe/probe.py" || exit 1
done
```

For the two Node probes, follow the [compiler setup](experiments/type-preview/README.md) first.

```sh
node research/experiments/type-preview/probe.cjs
node research/experiments/live-refactors/probe.cjs
```

## 1. Rescue changes that need each other

One agent renames a provider function (P), another updates its caller (C), and a third changes an unrelated tax constant (X). The [queue](../crates/vepo-cli/src/main.rs) tries the full combination first. If it fails, the queue filters candidates by their individual results. In this fixture it accepted nothing.

| Versions tested independently | Result |
|---|---|
| Base | Pass |
| P, C, X individually | All fail |
| P + X, C + X, P + C + X | All fail |
| **P + C** | **Pass** |

The information lost by filtering is that one change can repair another. **A failed test rules out the tested combination only.** Here the full batch reaches the tax assertion. Omitting X first recovers both halves of the rename in one additional check.

**First build.** On an unsuccessful queue, offer a bounded search in the dry-run report. Pin the base, candidate IDs and external test command. Rank omissions using the failed assertion, changed paths and declared dependencies. Try removing one suspect at a time, keeping declared groups together. Report a passing set, omitted work, checks spent and unexplored alternatives. Preserve queue order and strict landing behavior. Offer the set as a new proposal and require verification again before publication.

Test six-change fixtures against all 64 subsets. Give each strategy the same command budget. Compare useful groups recovered, latency and how often the answer changes with input order. Include cases with two unrelated failures so the one-omission strategy can lose. Only then try mixing independently attributable operations from competing attempts. [Zuul](https://zuulci.org/docs/zuul/latest/gating.html) provides precedent for dependencies and [PatchFusion](https://arxiv.org/abs/2607.01597) for combining repair candidates.

## 2. Give an interaction bug its own Delta

Agent A keeps missing quantities as `None`. Agent B changes a default-value check to test for zero explicitly. The existing tests for zero and one pass on all four versions. The experiment runs a common function against four inputs and looks for a disagreement unique to the combination.

| Input | Base | A | B | A + B |
|---|---:|---:|---:|---:|
| 0 | 10 | 10 | 10 | 10 |
| 1 | 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 | 2 |
| Missing | 10 | 10 | 10 | **None** |

The fixture specifies that missing quantities default to 10. I added just that example in a separate test Delta and replayed it through `vepo compare A B AB --cross-test --test-from example`. The base and both individuals exited 0. Only AB exited 17, the fixture's designated assertion failure.

**First build.** Let a repository supply a deterministic input generator, observation function and equality rule. Find and shrink inputs where the base and individual results agree but the combined result differs. Ask the reviewer which result is intended. Once confirmed, preserve the example in an independent test Delta. A third agent can repair the combination while both authors keep working. Retest against new parent IDs when either advances.

The script uses a fixed input list and a known requirement. Automatic generation, shrinking and repair remain open. Measure additional confirmed defects per minute on historical merges, reviewer rejection rate and reproducibility. Keep timeouts, flaky output and setup failures separate. [SafeMerge](https://www.cs.utexas.edu/~isil/verified-merge.pdf) studies semantic conflict freedom. [DiffTGen](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf) and [Learn2Fix](https://mpi-softsec.github.io/papers/TSE24-learn2fix.pdf) show how examples and human judgment can improve patch assessment.

## 3. Find a path between releases

A writer renames an invoice field from `total` to `total_cents`. Both generations of reader default missing fields to zero. The new writer sends 125 cents and the old reader silently returns **0**. Every version passes its own round trip.

The experiment composes four versions from three edits. Prepare reads either format and writes the old one. Activate reads either format and writes the new one. New drops support for old input. The current probe checks 0, 125, 126 and 5,000 cents. Each write and each delivery runs in a fresh process to isolate state across all 16 version pairs.

| Writer ↓ / reader → | Old | Prepare | Activate | New |
|---|---|---|---|---|
| Old | Pass | Pass | Pass | Wrong |
| Prepare | Pass | Pass | Pass | Wrong |
| Activate | Wrong | Pass | Pass | Pass |
| New | Wrong | Pass | Pass | Pass |

Only adjacent versions on **Old → Prepare → Activate → New** pass in both directions. Prepare and Activate are useful even though neither is the desired final implementation. A system that keeps only the winning patch would discard both.

**First build.** Accept a repository-defined writer, reader and value check. Generate compatibility edges from pinned versions. Return a candidate rollout path and the first counterexample for each blocked transition. Validate against real release fixtures, including delayed delivery and rollback. Persisted old records, queues, caches or a skipped release can invalidate this path. Require explicit evidence that old data is drained or migrated before removing its reader. [Pact's compatibility matrix](https://docs.pact.io/getting_started/terminology) and [AWS guidance on deployment order](https://docs.aws.amazon.com/wellarchitected/latest/devops-guidance/dl.ads.5-ensure-backwards-compatibility-for-data-store-and-schema-changes.html) are useful precedents. Vepo can try intermediate source versions before any release exists.

## Four more experiments

**See the future error at the call site.** In a separate TypeScript 6.0.3 language-service probe, widening a return type in A and adding a consumer in B each passed. Only A+B reported TS2322 for an unexpected `"sleep"` variant. Feed the [real compiler](https://github.com/microsoft/TypeScript/wiki/Using-the-Language-Service-API) snapshots from [VirtualView](../crates/vepo-direct/src/lib.rs). On hover, show only diagnostics introduced by the combination, with links to both changes. Start with fixed dependencies and compare 20 pairs against materialized `tsc` results. Defer to a Slot when generated sources or project resolution are uncertain. The probe used in-memory files independently of Vepo.

**Edit the merged preview and route corrections back.** A reviewer fixes two functions owned by different agents in one file. Use [integration review](../crates/vepo-cli/src/assumptions.rs) and [lifting](../crates/vepo-lift/src/lib.rs) to propose revised copies of A and B. Require unique ownership, check each copy independently, and recompose to exactly the reviewer's full tree including paths, modes and deletions. Keep ambiguous or joint edits on the combined result. Never move an author's ref automatically. Measure misrouting and abstentions on 30 seeded edits. [Jujutsu absorb](https://docs.jj-vcs.dev/latest/cli-reference/#jj-absorb) and [bidirectional lenses](https://www.cs.cornell.edu/~jnfoster/papers/quotient-lenses.pdf) inform this approach.

**Keep a refactor active.** A rename lands in one draft while a sibling adds a new caller. Store the approved transformation T. Require T(base) to reproduce the rename. Compare T(sibling) with ordinary composition and propose only the missing edits. Start with bound TypeScript imports. Reject ambiguous aliases and shadowing. Test for zero wrong rewrites across 20 cases. [RefMerge](https://arxiv.org/abs/2112.10370) provides precedent for replaying refactorings during integration.

**Spend executions on distinct inputs.** Two pricing choices crossed with four shipping choices give eight variants. Running both suites per variant costs 16 runs. With proven independence, two pricing checks plus four shipping checks suffice for exploration. First predict reuse in [compare](../crates/vepo-cli/src/verify_engine.rs) while still running every check. Record disagreements. Include toolchain, config, environment, negative file lookups and directory membership. Treat unrestricted shell traces as hints. A Delta ID prefix is insufficient as a tree digest. Keep an independent final check. See [BuildXL's two-phase lookup](https://github.com/microsoft/BuildXL/blob/main/Documentation/Wiki/Advanced-Features/Two-Phase-Cache-Lookup.md).

## What to measure next

Compare the cost of queue rescue with the current queue and with Git. Count the executions to reach a verified selection and report how many good changes each strategy recovers. Then expose the four-version comparison in the editor and CLI. The same comparison can return a type error during editing and a concrete failing input after execution.

Keep a common record of each question, the exact input versions, the observation method, the environment and the answer. Return a proposed change or a reproducible example when possible. Refs can advance while an answer is being computed. Show which inputs went stale and keep any approval tied to the precise reviewed tree.
