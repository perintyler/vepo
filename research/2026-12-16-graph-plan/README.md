# Review agent changes by behavior

[Pilot results](RESULTS.md) · [Interactive review](../2026-12-16-behavior-pilot/review.html) · 16 December 2026 UTC

16 December 2026 · Proposed plan · [Five experiments](../2026-12-16-graph-lab/README.md) · [Interactive lab](../2026-12-16-graph-lab/lab.html) · [First pilot](PILOT.md)

**Product goal.** When several agents offer plausible ways to solve a task, Vepo should find a concrete example where the choices matter, show the tradeoff, and let a maintainer turn a decision into a regression test. The output is useful even if the maintainer rejects every implementation.

**First engineering milestone.** Given a working group of changes, show whether removing one breaks a named check. Then use the same machinery in the opposite direction to find changes that make a failing example pass. The first product demo combines these results with a review by example.

## What the developer would see

An unfinished tariff charges 3 units per started minute. A 60,001 ms call should cost 6. The [invoice experiment](../2026-12-16-graph-lab/borrow.json) found two minimal ways to supply the missing rounding behavior. Either replace the meter or combine a configurable adjustment with a flag.

**Proposed next experiment.** Add a second consumer that displays elapsed whole seconds. Both existing solutions may affect it. Compare those solutions with a new candidate that rounds only inside billing. Give the reviewer the smallest input where the candidates differ.

> A 1,001 ms call costs 3 units in both versions. Should the usage screen show 1 completed second or 2 billable seconds?
>
> **1 completed second** · **2 billable seconds** · **Neither** · **Leave undecided**

If the reviewer chooses 1, preserve both the invoice rule and the display example in a proposed test. Rerun it on every remaining candidate and an independently written alternative. Show the matching versions, any unresolved behavior and the existing code diffs. If nothing matches, send the failing example back to the agents. The display scenario is a design proposal. The previous experiment tested billing alone.

## The shared architecture

The common operation is to **vary one thing, observe the result, and preserve the evidence for a decision**. Keep source history immutable. Many attempts can refer to one version. One human decision can constrain many future versions.

```text
 Existing Delta graph       Independent test or example
          │                            │
          └──────────┬─────────────────┘
                     ▼
          Pin inputs and plan a bounded comparison
                     │
                     ▼
          Materialize only what the check needs
          Confirm source and starting state
                     │
                     ▼
          Run and record each attempt independently
                     │
           ┌─────────┴───────────┐
           ▼                     ▼
     Known expectation      Open product question
     Show a failure,        Show an example where
     rescue or unknown      observed behaviors differ
           └─────────┬───────────┘
                     ▼
          Review → proposed test → fresh check
```

| Experiment | What varies | Evidence needed | Honest conclusion |
|---|---|---|---|
| Removal preview | Full set, then one change omitted | Same check on independently observed combinations | Removing D broke this check in this group |
| Missing work | Add one or two siblings to a failing task | Fixed test, counterexamples, proper subsets | These tested additions were sufficient here |
| Review by example | Candidate and input | Actual output, behavior groups and a human answer | These candidates match the chosen examples |
| Migration order | Ordered path through versions | Seed, intermediate state, migration ledger and normalized output | This sequence changes the observed row |
| Conflicting promises | Allowed outcomes and explicit constraints | A complete finite domain or a sound solver with a checkable result | No outcome fits this stated model, or no tested candidate fits |

The first three can share a candidate comparison loop. Migration history needs a runner that resets state between paths and preserves it within each path. Equal source trees can have different histories. The promises experiment can run without a source tree at all. Share the evidence and review interface with it. Implement a solver only if real tasks justify the cost.

### Keep the first version small

- **Reuse current code.** At the lab revision, [run_compare](https://github.com/perintyler/vepo/blob/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b/crates/vepo-cli/src/verify_engine.rs#L667-L799) already crosses test sources with candidate implementations. [CompareCell](https://github.com/perintyler/vepo/blob/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b/crates/vepo-core/src/interface.rs#L637-L659) relates a test source, implementation, outcome, exit and log. The [counterfactual records](https://github.com/perintyler/vepo/blob/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b/crates/vepo-core/src/interface.rs#L487-L533) already express test identities and uncertainty. Recheck these paths on the current revision before implementation.
- **Prototype outside production.** Use one local research driver, an append-only JSONL attempt file and a static report. Keep source objects in Vepo. Begin with maintainer-supplied inputs and one deterministic check that emits a value. No new daemon, graph database, scheduler, model training, automatic merging or test skipping.
- **Keep policy separate from measurement.** A passing check means the stated expectation held for that input. Two different successful outputs create a question. Only an explicit answer creates an expectation. Preserve abstentions and allow “neither.” A proposed test needs review before it enters the repository.
- **Keep recovery separate.** Observations may expire. A recovery journal must remain authoritative through interruption. The graph pilot must never become another mechanism for Slot ownership or write capture.

### The minimum record for a decision

| Record | Required information |
|---|---|
| Comparison | Decision being made, base, ordered immutable Delta IDs, source manifest, test identity, fixture and input, command, environment and dependency fingerprints, budget |
| Attempt | Unique ID, observed source and starting state, raw and normalized output references, check identity and count, exit, uncertainty, attempt cost and retry link |
| Decision | Exact alternatives shown, example, reviewer answer or abstention, proposed assertion, replay results and references that have since moved |

Keep local records private and avoid copying secrets from the environment or logs. Retain the distinction between intended and observed inputs. Do not treat a matching content ID as proof of what ran. Re-run a decisive observation independently. Inconsistent repeats, missing tests, broken setup, incompatible bases and unverified trees are unresolved. Show structural conflicts separately.

A relation such as “D is required” is meaningful only for a particular set of versions, check, input and state. In the dashboard experiment, removing D is fine in many combinations. For a passing set of four changes it breaks the budget. A permanent dependency between two branches would misrepresent that result.

## Delivery sequence

| Stage | Deliverable | Condition for advancing |
|---|---|---|
| 0 · Trust the observations | Independent source checks and a replayable attempt log | Detect a deliberately mixed tree, reject missing checks, preserve contradictory reruns and identify moved references |
| 1 · Remove | One on-demand preview for a group of changes | Reproduce the dashboard failure and a harmless omission. Show the affected output and a repeatable command |
| 2 · Add | Search for a minimal rescue under the same check | Recover both invoice routes, reject the hardcoded shortcut and the deleted test, identify untested combinations |
| 3 · Ask | Generate a distinguishing input and save the reviewed answer as a proposed test | Separate behavior groups without giving duplicates extra weight. Validate on a held-out input and a new implementation |
| 4 · Field trial | Compare against a Git script and ordinary review on real tasks | Maintainers change actual decisions or reach defensible decisions with less effort at a comparable execution budget |
| 5 · Specialize selectively | Order-sensitive replay or finite constraint checking | A real task requires state history or a complete domain. Keep each optional and independently testable |

Stages 0–3 form one short research cycle. Give the combined review experience to a user before investing in stages 4–5. The [pilot card](PILOT.md) defines the scope, controls and stop conditions.

## Relationship to ongoing correctness work

The [false verification pass](../2026-12-16-slot-correctness/README.md) reproduced on 6b09f9c and the simulated merge of draft #50. Use disposable, independently materialized trees for research until the current build proves isolation. Require the preserved-timestamp cases, changed-time controls and a fresh projection comparison on each supported backend before relying on pooled execution. Do not wait for a runtime redesign to prototype the review experience.

The existing [architecture memo](../2026-12-15-graph/archive/ARCHITECTURE.md) separates source history, execution evidence and private recovery. This plan reuses that separation. The new piece is the path from a human decision back to a test.
