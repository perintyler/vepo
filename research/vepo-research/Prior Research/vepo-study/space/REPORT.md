# Repository combinations as a product space

An integration plan fixes a Git base, ordered immutable Delta inputs, and the checks that matter. Its coordinates can be optional Deltas, mutually exclusive alternatives, or staged changes. A choice vector determines a composition request. Vepo can produce a clean candidate, first-class conflicts, or an unresolved request. Different requests can yield identical source for an observer while preserving distinct Delta IDs and histories.

For a check with a known complete input projection, execute one representative per distinct projected input. Keep the composition rules and check verdicts as separate relations. Shared coordinates act as separators. Once the last relation using a coordinate has been evaluated, carry forward only the still-needed coordinates and accumulated verdict. This reduces the search when checks have local scopes. The number of required check evaluations is bounded by the sum of the sizes of the local scope products, before grouping multiple checks at the same witness. The separator calculation keeps at most one state for each assignment of the frontier values and each aggregate verdict at that depth. A repository-wide check can still demand the entire product.

## Executable fixture

[pilot.py](pilot.py) creates a new disposable Git repository, eight named Vepo Deltas, and a fixed trusted [verifier](checks.py). It uses immutable IDs for composition and checking. The native private check runner places its checkout caches under the scratch directory. It runs three semantic checks.

| Check | Declared scope | Result |
| --- | --- | --- |
| Wire compatibility | wire, producer, consumer, repair | The modern wire, batch producer, and streaming consumer fail together until the repair is present. |
| Adapter requirement | wire, adapter | The optional adapter requires the modern wire. |
| Telemetry feed | consumer, telemetry | A streaming consumer with optional telemetry enabled has an unavailable external observation. The trusted fixture emits an explicit unknown. |

Choosing both wire replacements creates a real Vepo conflict on the same text anchor. The two producer proposals independently edit the same bytes and compose idempotently in this fixture. They have distinct immutable IDs, including the composition of the pair, and the same six facts. The optimized run first checks these exclusion and alias witnesses, then canonicalizes their choices. The full set of 256 raw masks contains 64 structural conflicts and 192 clean candidate histories. The 192 clean histories represent 96 unique combinations of the six mutable facts.

The declared scopes constrain what each Python check reads. A projected witness selects only the independent Deltas needed to set its scope and leaves other facts at base values. The pilot matches each witness's scoped bytes to the requested assignment and measures its verdict with `vepo check`. A single native invocation can evaluate several checks when their canonical witness is the same. The fixed verifier code is pinned in the fixture base. The source fingerprint is a digest of the complete six-fact tuple. Those files are the fixture's only mutable source.

The oracle independently composes each raw subset in the same order. It records full immutable IDs, conflict objects, and fresh native check receipts for every clean candidate. The comparison tests fixture composition predictions, individual factor verdicts, and aggregate counts. A conflict is separate from semantics. On clean candidates, a demonstrated failure takes aggregate precedence over unknown, and the vector retains both observations. Missing or malformed verifier receipts terminate the pilot with an error.

## Observed results

| Operation or result | Exhaustive | Projected |
| --- | ---: | ---: |
| Raw masks materialized | 256 | 32 |
| Distinct immutable Delta IDs inspected | 256 | 32 |
| Distinct clean fact tuples inspected | 96 | 29 |
| Actual `vepo compose` calls | 247 | 23 |
| Actual `vepo grep` calls | 192 | 31 |
| Actual native `vepo check` calls | 192 | 29 |
| Actual predicate evaluations | 576 | 34 |

The projection saved **224 materializations, 224 compositions, 163 native check invocations, and 542 predicate evaluations** against fresh exhaustive execution. Common setup and audit are outside both columns. The audit includes an independent bounded `vepo experiment` run. These are operation counts for fixture correctness. Runtime and throughput were unmeasured.

The separator calculation visited 45 distinct memo states and reused 42 results. Its largest live frontier contains three coordinates. The wire coordinate joins the adapter and compatibility relations, and the consumer coordinate joins compatibility with telemetry. The calculation counts complete assignments without composing them. The full mask walk in the pilot is the independent comparison. Producer-off has one raw realization and producer-on has three, so the same recurrence counts both distinct clean sources and raw choices.

| Outcome | Raw masks | Distinct clean fact tuples |
| --- | ---: | ---: |
| Pass | 90 | 46 |
| Fail | 76 | 36 |
| Unknown | 26 | 14 |
| Conflict | 64 | — |

The wire check passes across the base and every conflict-free singleton or pair. Mask 21 adds modern wire, producer, and consumer and fails. Adding the repair gives mask 53 and passes. This pair is a counterexample to upward pruning of failed combinations, even with separate files and clean composition. Mask 144 returns unknown. Mask 149 contains that unknown alongside a demonstrated wire failure.

A 37-subset run of the existing `vepo experiment` sampler observed 24 passes, four failures, one unknown and eight conflicts. It found the adapter's need for the modern wire and left 219 subsets untested. All 12 wire-check failures went unseen. This is a comparison with one exact fixture and budget. The directed run is given scope knowledge the generic sampler operates without.

Two incomplete-scope controls keep the oracle intact. Omitting the repair gives 12 incorrect wire verdicts and labels six passes and six unknowns as failures. Omitting the consumer also gives 12 incorrect wire verdicts and labels six failures as passes and six as unknown. A sentence such as “this check depends on these paths” needs evidence before it can support skipping work.

## When the reductions are valid

- **Policy or design knowledge** fixes allowed choices, composition order, and check scopes. Composition independence needs separate evidence even for independently authored proposals. The pilot's single common base, file layout, and fixed fixture definitions are premises.
- **Exact scoped evidence** consists of the selected source tree, expected absences, file modes and symlinks where relevant, artifacts, check identity, and runtime inputs. Its scope is specific to an observer. Matching facts support reuse for the identified observer. Require separate evidence for provenance equivalence and interchangeability before composition. The algebra investigation also found equal reported read bytes and executable flags for a symlink and a regular file which Vepo grep and Git export distinguish.
- **Composition preservation** is an additional premise. The local ancestry experiment from the algebra investigation shows that adding a path-disjoint Delta can change the common ancestor used by composition and therefore change a projected file. Substitution before future composition needs evidence that the projection survives the change in context.
- **Observed or guessed dependencies** are candidates for a relation, with provenance and freshness. Read traces cover a particular run and can miss alternate branches or changes in discovery. Unavailable sources, unknown scope, or an unproven composition premise leave decision cells unresolved or require an exact check. The two omitted-input controls quantify the cost of treating a guess as complete in this fixture.
- **Local early failure** only applies after the relevant factor's full allowed inputs have been fixed or a violation holds over every completion in its relation. A failed subset leaves unobserved supersets open. A missing or unknown relation entry provides no passing evidence.

## Next experiment on an actual Vepo workload

Start with the producer, consumer and held-out contract scenario from the earlier ci66 investigation. Pin participating Delta IDs, the observed target, parent ancestry, compose order and verification profile. Give each check a trusted input selector and an explicit fallback. Use a narrow, intentionally scoped check under `virtual_compute` when Linux FUSE and Bubblewrap are available. Vepo's selected Merkle tree, sealed artifacts, execution recipe and pinned runtime can provide input identity for action reuse. The frozen host ID is a trusted caller assertion. The fixture evidence covers native private checkouts. Testing the Linux path and cache reuse remains future work.

Build a hypergraph from trusted factor scopes and independently established composition constraints. Use groups for mutually exclusive alternatives and keep moves, build configuration, package selection, root metadata, and provenance-sensitive operations conservatively scoped. Fixed runtime artifacts and dependency lockfiles can create shared coordinates. Choose a small separator frontier before allocating expensive work. Unknown or privacy-sensitive global checks belong in the unsliced portion. Retain bounded `vepo experiment` sampling for discovering unexpected interactions and for debt represented by uncertain scopes.

For an initial supported feature, put the planner in front of existing verification, with two strength levels. After each save, prioritize candidate checks using declared partial relations and unresolved cells. Share a check result only across equal enforced input projections, with a receipt identifying the pinned action and the exact evidence it supports. Skip composition entirely only for a component with a separately established composition-preservation condition. Until that condition can be checked on real histories, obtain the actual source view before comparing projections. Rebase a selected full candidate onto the exact observed target and check that candidate fresh under the existing policy. Keep results diagnostic.

Use the ci66 watcher at its existing operating limits of one repository, one common base, explicit groups and at most 16 native or 32 virtual combinations. The watcher consumes saved refs, can miss intermediate saves, and ties evidence to the exact sampled IDs. Hold back a randomized set of composite candidates, plus adversarial fixtures for missing dependencies, moves, common-ancestor drift, runtime changes and unknowns. Compare under the same per-save check budget. Record actual checks avoided, fresh-oracle false passes and false failures, unknown coverage and invalidation on a moved base or head. Stop sharing an affected relation when a held-out exact observation disagrees. Larger combinatorial plans should be justified by gains on that real workload.

## Reproduce

Use Python 3.10 or later and a local Vepo binary supporting native `check` and `experiment`. Supply an absolute binary path and a fresh output directory outside the checkout.

```sh
scratch=$(mktemp -d)
python3 -B research/repository-space/pilot.py --vepo /absolute/path/to/vepo \
  --output "$scratch/repository-space"
```

The output includes the disposable Git repository and Vepo store, native-check scratch, and a JSON receipt with all 256 oracle rows, 34 factor rows, 37 bounded-sampling rows, and exact IDs. [observations.json](observations.json) retains the measured summary, fixed scope and exact witnesses from this run. A fresh run creates fresh Delta IDs.

The recorded fixture base is `9b92ccf3b0762942a3c27c1bab1ca56a63f31c72`. The supplied binary reports `vepo 0.1.0 (5a6883f, dirty)`. The exact binary digest and full receipt digest are in the retained observations. The research Delta descends from saved Delta `77bcac46f2ed2704e4f0cea70e892d2da746d05902c27b40c24b80db6e8004b9`, based at Git `cb194d61fda3c3485fbdfb024e86185e4f77ee8b`. The local Git commit `68ced4d352457ef5aaa01f86e7adf314d6c07bf2` records the exported ci66 baseline.

Repository references include [the integration watcher](../../examples/integration/README.md), [shared computation](../../docs/SHARED_COMPUTATION.md), and [the bounded experiment planner](../../crates/vepo-cli/src/experiment/plan.rs). The prior ci66 findings refer to local Git `68ced4d`.
