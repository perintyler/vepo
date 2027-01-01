# Measuring independent contribution on Vepo

The six original ci66 contributions occupied disjoint files and retained all 53 lifted operations when composed. They still shared Rust test scopes, and the restart and virtual watcher fixtures relied on the watcher contract. Vepo can measure structural independence directly from immutable revisions. Finding **productive** independence requires check receipts, changes that survive integration, and acceptance outcomes. The retained history supplies the first of those measurements and a starting point for collecting the others.

## Retained contribution histories

`measure.py` captures exact heads, bases, ref transitions, operation identifiers, integration reviews, projected check selections, and executed parser receipts. It emits a directed hypergraph and a summary. The captured roles below are retained contributions to Vepo. The ref log identifies named roles and transitions. Its client labels and timestamps leave historical agent identities and effort unknown.

| Contribution | Immutable head prefix | Changed paths | Lifted ops | Rust test crates selected |
|---|---|---:|---:|---|
| watch | `1b9711a9a5ea` | 2 | 24 | CLI, MCP |
| plan | `28bcf73434e4` | 2 | 4 | CLI, MCP |
| docs | `b1ae23b6f652` | 2 | 6 | 0 |
| handoff | `860e307da56c` | 6 | 17 | All 7 |
| restart | `014d838e7c02` | 1 | 1 | 0 |
| virtual | `1aa2deb5abcd` | 1 | 1 | 0 |

All six heads share Git base `cbf4767e8b8402f18a547b2fde29ab2224f0f315`. The composition bound to `ci66-g4` in ref-log operation 2198 has exactly those six immutable parents. It is `99929dca204de1cf28e90fdeda774a6c6777e47754751baff6c46d9bcc19d217`. The recorded lag between the last original role save and the composition binding is 0.654 seconds. This measures an interval between two observations. Time spent planning, checking, communicating, and editing between saved revisions is unavailable.

Rebase operation 2199 changed the Git base to `cb194d61fda3c3485fbdfb024e86185e4f77ee8b`. The resulting `ci66-g4` head `c3d31ed52850b909e6007b859e224b1bf3aee1057df10df041dd47ee521f7226` retained 49 old operation keys and lost four old documentation hunk keys in the operation-key comparison. Its total stayed at 53 operations. All four documentation keys shifted by 14 lines. The signed added and removed lines for that file are identical before and after the rebase. A key-only invalidation rule would have flagged all four edits despite preservation of their text changes. `ci66-safe` head `77bcac46f2ed2704e4f0cea70e892d2da746d05902c27b40c24b80db6e8004b9` contains 56 operations. `ci66-isolation-011156` head `44efe0a0e9b324689ccc3d93c08eca5cd72f30995d46e459aa718ace38493ad5` contains 69 and began as an alias of the safe head in operation 2218. These three refs are stages of the integrated lineage. The nine historical ref logs contain 48 transitions, including nine creations, and reach their recorded creation events. Parent review data was available throughout those recorded transitions.

Historical acceptance receipts and per-head execution receipts are unknown. At capture, the observed local Git target was `d6036f206787580a4b0f6d8548b43e1579589ecf`. `README.md` and `crates/vepo-cli/src/main.rs` were the only two of the 20 isolation candidate paths that changed on that Git target relative to the candidate's Git base. This provides evidence about the local target tree. Human acceptance of functional outcomes still requires separate records. Model calls, tokens, active human minutes, and directed handoffs are also unknown. Each remains null in the summary.

## Dependency, invalidation, and density measurements

| Relation among the six original roles | Linked pairs / 15 | Evidence |
|---|---:|---|
| Same changed path | 0 / 15 | Exact virtual operation inventories |
| Same lifted operation key on the same base | 0 / 15 | Exact virtual operation inventories |
| Shared Rust test crate selected | 3 / 15 | Executed pinned repository selection rule, reconstructed manifest metadata |
| Shared formatting step selected | 15 / 15 | Pinned check script schedules workspace formatting |
| Source-level contract dependence | 7 / 15 | Directed inferences with exact consumer source matches |

The six-input composition is one observed hyperedge. Expanding it to 15 pairwise dependencies would hide the difference between jointly integrating once and needing each other's work. The graph stores ref moves and DAG parents as distinct receipts. Footprints are keyed by Git base, path and lifted operation key. Cargo dependency edges come from the exact manifests. Check-selection edges show the output of the exact `scripts/check-select.py` executed with the dependency names, manifest paths and changed paths it uses. They describe selection. Execution requires its own receipt. Inferred contracts point from provider to consumer. The source matches show use of the `watch_ms` and `virtual_compute` contract. Contracts can involve prior base functionality and require exact-head interventions to establish which proposed change is necessary.

The configured Rust checks couple watch, plan, and handoff. The handoff changes reach every workspace crate's tests through the reverse closure of its Rust edits. Watch and plan select the same two crates. Restart and virtual supply runnable Python examples whose changed paths trigger only formatting in this local check selection rule, so a generic green check would miss those examples' behavior. The dependency bottleneck in this cohort is verifier scope and contract coverage across disjoint files. The time to bind the composition was already short on this observed attempt. The experiment supplies no overall coordination cost estimate.

The executable probe ran an actual `vepo syntax --stream` session on the first composition, g4, safe, isolation, and isolation repeated. It issued one request per revision and path for `flow.rs` and `flow/plan.rs`. All ten results were clean. The first revision parsed both files. The rebase and safety head reused both inputs. Isolation changed both inputs and parsed both. The exact repeat reused both. That is four actual parser calls for ten requests, with immutable revision, input digest, path, language, and result on each receipt. The probe establishes reuse for these source diagnostics. It leaves compilation, whole-check reuse, and historical check frequency unmeasured.

The exact safe head's `examples/integration/watch.py` ran against the investigation binary in a disposable Git repository. Its assertions observed six check invocations across startup, an incompatible pair, repair, owner restart, target advance, and verifier input replacement. The mismatched pair failed and the repair passed. The fixture's two synthetic role heads and its checker log are separate graph objects from the ci66 contributions. For this wave, the graph records the collector's exclusive assignment and selected exchanges between the three actual agents, marked as collaboration metadata supplied with the capture. The wave snapshot includes the three refs, collector revision `fc07049b02e419a41d68ed84e08293936c37f9a6dea76f08e4be91a9729a7d44` and the Space pilot artifact revision `2aa4cc7cd1bd67dc4f03392855b34908630cb5daf5c29d840c25a808dbb85a50`. The sampled messages represent evidence exchanges. The full communication and model-cost records are unavailable.

Two companion experiments constrain what to infer from these results. Algebra found an all-clean, same-base ancestry case where flattening a composition changed a reverted file's result. Binary regrouping also changed content in a companion fixture, and two standalone passing edits to disjoint source files failed after composition. Equal visible bytes and equal operation inventories left ancestry-sensitive behavior undetermined. Space's fixture exhaustively compared 256 masks and found that 29 projected native checks matched the verdicts of 192 fresh checks on structurally clean candidates for the declared scopes. Omitting a relevant scope dimension yielded 12 wrong answers. Treat scopes as verifier contracts with counterexamples and fail-closed fallback. Keep exact ancestry until the composition establishes the candidate.

## Instrumentation for a prospective trial

Emit the following events at the point of use. Use separate cohort IDs and a source field for measurement versus inference. Bind revisions by immutable ID. Use pseudonymous actor IDs and keep raw prompt content out of the shared audit stream.

| Event | Required data |
|---|---|
| Assignment | Task, block, actor, treatment, permissions, Git base, timestamp |
| Interpretation input | Actor, read or receipt digest, exact revision, seen time, sender if shared |
| Saved contribution | Actor, exact revision, parent IDs, operated paths and lifts, ref-log ID |
| Coordination | From and to, issue or contract ID, human versus agent, timestamp, receipt acknowledged |
| Verification | Exact candidate, ordered contributors, base and target, policy, build or action key, direct inputs, upstream artifact digests, completion or invalidation status, CPU and wall time using runner accounting |
| Inference accounting | Task, actor, provider request ID, model, input/output/cached/reasoning tokens when reported, retries, cost or budget consumed |
| Acceptance | Task capability, blind reviewer, exact integrated candidate, hidden test verdict, regression and disposition, reviewer active minutes |

A source, target, profile or dependency change counts as consequential invalidation when it makes a prior live receipt unusable in its documented scope. Report invalidated receipts divided by eligible before/after comparisons. Preserve the reason and separate stale, failed, cancelled, repeated, cache-hit, and executed results. A stale receipt measures churn even when a fresh result passes. A scheduling hint may be based on inferred edges, but its false negatives are determined against the held-out full verifier. Reserve unknown when a receipt has no after-state, no matching profile or missing provider data.

Measure credited functionality by accepted task outcomes after the full integration gate and blind review. For each functionally accepted candidate, compose exact leave-one-role-out variants on the same reference lineage when valid, then rerun the same hidden capabilities. Record losses, gains, structural incompatibilities and unavailable results. Pair removal can distinguish some jointly necessary work from stand-alone contributions. Shared marginal credit can exceed the number of accepted functions, so count each accepted function once in throughput. Report structurally disjoint pairs, consequential interaction density, and receipt invalidation with separate denominators. Evaluate each measure alongside inference spend, check CPU, human active minutes, and directed handoffs. A drop in visible messaging may conceal increased reviewer work.

### Trial

Use a randomized 2 × 2 design across 24 real Vepo work packets, with a fresh agent team in each condition per packet. Match packets for interface coupling, change size and cross-crate dependency footprint. Freeze packet definitions, exact starting bases, success capabilities, verifier profiles, stopping rules, and an independent held-out integration oracle before exposing any task to agents. Randomize arm order within task blocks and hold model, team size, inference cap, retries, tooling and check capacity fixed. Isolate study contexts so packets and fixes cannot leak between conditions. Review integrated changes blind to the arm. The work packets must exercise real Vepo code. Synthetic canaries may verify that instrumentation catches missed invalidations, with their outcomes reported separately.

| Intervention | Mechanism and prediction |
|---|---|
| Baseline | Existing division by area, guarded saves, ordinary compose and checks |
| Contract ownership | Give one role responsibility for a versioned interface and give the consumer role an independent cross-boundary acceptance check. Expose exact receipts to affected roles. This should uncover consequential coupling earlier, with a possible rise in early handoff traffic. |
| Receipt-aware scheduling | Prioritize check steps from exact input and upstream artifact identities. Run uncertain scopes fresh, with a shadow full verifier on the same accepted candidate. This should reduce duplicate compute and make untouched predictions auditable. |
| Combined | Test both interventions together, including whether narrower feedback increases cross-role throughput after integration. |

Primary outcome is accepted capability per fixed team inference budget. Also report accepted capability per human active hour and check CPU, plus the provider-reported token breakdown and task completion fraction. Compare arms within task blocks and show per-packet changes with interval estimates. Keep unfinished and interrupted tasks in the assigned arm. A material improvement is a prespecified 15% gain in the primary outcome, with no more than 10% extra human active time and zero shadow-verifier false passes on acceptance candidates. These are trial decision thresholds. If a scoped receipt predicts a pass and the held-out verifier rejects it, suspend the reuse rule, retain the counterexample, and count the miss in the assigned arm. If the confidence interval still includes both worthwhile gain and harm, report the trial as inconclusive and expand the task cohort before adopting either intervention.

Test the sharper prediction that the contract intervention lowers severe integration invalidations even when file overlap remains zero, while scheduling lowers executed check CPU at unchanged task acceptance and contract-violation rates. An initial replay can preflight both with the real six-parent ci66 composition held fixed. Run each known watcher acceptance predicate on the exact merged head and its valid leave-one-role-out candidates. Keep synthetic ancestry and missing-scope cases as separate sentinel suites. Then test the prospective staffing question on new packets before changing role boundaries.

## Verification

The offline summary and hypergraph reproduce the captured findings. The watcher fixture passed as described above. Offline `vepo check` on the first collector save `fc07049b02e419a41d68ed84e08293936c37f9a6dea76f08e4be91a9729a7d44` passed formatting and clippy, then stopped with test exit 101. Two of the inherited `capture_off_isolation` tests reported `sandbox-exec: sandbox_apply: Operation not permitted`. A third could not find an expected file. The check ran from Vepo's private macOS checkout. Its report applies to that exact snapshot and environment. The subsequent collector and data changes were verified by running the Python capture and replay. The full check log is in the investigation scratch directory.

## Replay

Use Python 3.11 or later. Run from the Vepo repository with the required Deltas in its store and direct outputs to scratch.

```sh
python3 -IB measure.py capture --vepo /absolute/path/to/vepo --out /tmp/independence-capture.json --fixture
python3 -IB measure.py analyze capture.json --summary /tmp/independence-summary.json --graph /tmp/independence-graph.json
```

`capture.json` contains the recorded snapshot and all full head IDs. Offline analysis requires only this file and the script. Live replay verifies that each ref-log head matches the status snapshot, and fails if a selected ref moves before its observation. Omit `--fixture` to collect the real history and syntax receipts without creating a disposable fixture Git repository. Use repeated `--wave-ref` arguments to include current-agent refs and `--collaboration` to attach observed assignment and message metadata. Captures record the Vepo binary version and digest.
