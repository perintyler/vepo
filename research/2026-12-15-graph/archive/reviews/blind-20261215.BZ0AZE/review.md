# Independent review of seven Vepo experiments

December 15, 2026. Each experiment went to one separate AI reviewer with a fresh context. Each reviewer saw their assigned probe and brief, with access to relevant supporting code. They did not receive the earlier conversation, benchmark results or other reviews. They knew the stated purpose of the experiment. This review uses one model across reviewers and does not measure agreement between reviewers.

The review concerns research prototypes based on Git commit `0c04464`. The local Vepo CLI reported `0.1.0 (0c04464, dirty)`. Each heading records the experiment's Delta ID prefix. File references in this copy point to text snapshots at the reviewed Delta IDs. All extra cases used temporary fixtures or in-memory inputs.

## Queue rescue · e949d1880591

**Build a read-only suggestion first.** The three-change fixture does recover the provider and caller together. Its fixed check decides success differently from the real queue.

- [The probe](cited/e949d1880591/research/experiments/queue-rescue/probe.py.txt#L36) compares output to `True`. The [queue](cited/e949d1880591/crates/vepo-cli/src/main.rs.txt#L5851) inspects the exit status. Running the same command through the queue accepted all three changes even though the command printed `False`. Exiting 17 on failure made the queue accept none. Use the same pinned verifier for both.
- Change X to a second rename of the caller. The first omission now conflicts and stops the search before it reaches the passing pair. Record a structural conflict as an unsuccessful trial and continue. Distinguish infrastructure failures.
- With two bad changes X and Y, unrelated good changes A and B, and the interdependent P and C, the reviewer evaluated all 64 subsets. The queue found AB. The single-omission search returned nothing. PCAB passed. Keep the existing fallback. Report the budget spent and avoid claims of optimality.
- I also checked the temporary name at lines 37–38. Composing A and B as AB in a disposable repo replaced an existing AB ref. Keep scratch proposals in memory or allocate unique, guarded names.

**Acceptance test.** Assert the result, exact check count, preservation of existing refs, and unchanged strict landing decisions in all four cases.

## Interaction tests · 94e28d9c198a

**Restrict the first implementation to deterministic, independently replayable inputs.** The quantity fixture found the expected missing-value case and the four exit statuses were 0, 0, 0 and 17.

- [The replay check](cited/94e28d9c198a/research/delta_experiments.py.txt#L161) indexes results by implementation alone. [Cross-testing](cited/94e28d9c198a/crates/vepo-cli/src/verify_engine.rs.txt#L715) can include tests from the candidates themselves. The reviewer put the missing-value check in B and gave the example Delta only a non-test edit. The probe still passed with eight rows supplied by B and AB and zero rows from the example. Require exactly one row per expected implementation from the pinned example ID, and verify which assertion failed.
- Discovery imports a module that runs tests, then submits inputs in a batch. Replay appends the new case after existing cases. With a stateful variant, all four versions returned 10 for a fresh first call with `None`, yet discovery and replay still reported a difference. Run a fresh process per input or record and minimize the triggering sequence.
- [The synthetic filter](cited/94e28d9c198a/research/experiments/interaction-tests/probe.py.txt#L9) and the real filter are separate. Python treats `1` and `True` as equal. An implementation changing a number to a boolean can escape detection. Use a shared comparator with an explicit type policy.

**Acceptance test.** A missing external test, an unrelated exit 17 and inconsistent fresh-process output must all prevent a confirmed independent regression.

## Type preview · ef90428d1722

**Proceed with a limited compiler adapter.** The reviewer independently materialized all four programs and ran TypeScript 5.9.3 with `tsc --strict --lib es5 --noEmit`. Only the combination reported TS2322 at `view.ts:1:7`. A version using local imports also worked.

- [The language service](cited/ef90428d1722/research/experiments/type-preview/probe.cjs.txt#L11) requests consumer diagnostics only. Adding an unresolved generated type to the provider hid the combination error. All four consumer results were empty while the provider reported TS2307. The fixture's missing standard library also causes eight TS2318 global diagnostics per view. Require a resolved project or return unknown.
- An unrelated assignment can produce TS2322 at the same offset as the new error. Compare file, source context, message, code and multiplicity. An equal code and offset do not establish identity.
- The probe constructs a new service for each view. Reusing one with its fixed script version produced four empty results. Content-based versions restored the expected diagnostic.

**Acceptance test.** Compare full-project output with materialized compiler runs across the proposed 20 pairs. Include generated imports, duplicate diagnostics, library configuration, and transitions between views.

## Live refactors · f09be8c80953

**Keep this review-only until the target binding is proven.** The supplied fixture preserves the local name, rejects an aliased source import and leaves a different import string alone. The transformation is idempotent on that example.

- [The edit](cited/f09be8c80953/research/experiments/live-refactors/probe.cjs.txt#L5) recognizes the spelling `./api`. Two directories can each contain a different file with that relative path. In the reviewer's example, applying the migration to both consumers cleared the intended compiler error and silently changed an unrelated consumer's output from `local` to `wrong`. Both compiled.
- With `export type lookup = number` and only a value export named `find`, migrating an `import type` broke valid code with TS2749. Reject type-only or ambiguous bindings until the symbol's meaning is verified.
- The probe exercises a string in isolation. The next test should pin a real base and sibling, replay the approved transformation on the base, compare with ordinary composition and check both authors' refs remain unchanged.

**Acceptance test.** Resolve each import against a pinned compiler configuration. In a two-directory fixture only the approved symbol should change. Require unchanged behavior of the unrelated consumer, a no-op on a second pass, and no proposal if the ordinary composition already incorporates the migration.

## Review routing · 2694147bab7a

**Propose corrections for uniquely owned declarations only.** The initial probe passes for a hand-labeled file. Its comparison can accept incorrect edits.

- [The same replacement loop](cited/2694147bab7a/research/experiments/review-routing/probe.py.txt#L29) constructs both the reviewed and recomposed outputs. Adding a third function `tax()` returning 30 and assigning the correction `("30","31")` to `price` changed tax in both outputs. They matched while price remained untouched. Pin the original composition and compare against an independently edited preview.
- The probe forks by name. Moving parent A between composition and fork injected an unrelated `meta` change while the single-file check passed. Comparing stripped CLI text also loses surrounding whitespace. Pin IDs, verify ownership and compare the complete tree, including modes and deletions. [Integration review](cited/2694147bab7a/crates/vepo-cli/src/assumptions.rs.txt#L240) examines immediate parents, so keep the pre-edit composition for attribution.
- A price-only edit omitted B2 but the script still tried to compose it. A review mixing joint price edits and privately owned shipping changes left out the joint price correction. Preserve unchanged parents and retain joint edits on the combined version.

**Acceptance test.** Require an independent target tree, verify each proposal's changed declaration and refuse stale or ambiguous parentage. Cover one-sided edits, mixed ownership, wrong keys and moving refs.

## Rollout paths · 822062d54806

**The graph search works for its stated model. Keep it offline.** The supplied probe passed. The reviewer exhaustively verified shortest paths for all 49,152 combinations of four-node directed graphs without self-loops and distinct ordered endpoints. Each traversable edge requires successful observations in both directions.

- [The graph](cited/822062d54806/research/experiments/rollout-paths/probe.py.txt#L29) comes from a manually specified model. The [Vepo fixture](cited/822062d54806/research/delta_experiments.py.txt#L200) separately asserts the expected chain. Making Prepare misread only 126 cents went undetected on the original samples. Adding 126 then stopped the fixture instead of returning a blocked transition and its witness.
- The fixture prints a specific 125-cent example but only asserts mutual edges and self-round trips. A fallback of −1 instead of zero still passed. Preserve the directed observations and assert the exact examples.
- A Prepare record carrying `{"total":125}` survives an Activate stage and becomes zero if New reads it. Rollback has the symmetric risk. Reversing a route with two-way edges does not test retained records. Distinguish missing evidence from an observed failure.

**Acceptance test.** Derive the graph directly from observed samples and return a blocking payload. Include old records delayed by two releases, skipped stages and rollback after new-format writes.

## Check reuse · d1fee4a8c1b4

**Measure predictions in parallel with real checks. Keep every execution.** The [arithmetic fixture](cited/d1fee4a8c1b4/research/experiments/check-reuse/probe.py.txt#L5) ran 16 evaluations with six groups and four disagreements when one dependency was deliberately removed. It supplies the dependencies itself. The ten potential repeats are not measured savings.

- Creating an empty `override` file changed a shell test's result without changing the declared pricing input. Missing-file probes and directory membership matter. [Manifest collection](cited/d1fee4a8c1b4/crates/vepo-cli/src/verify_engine.rs.txt#L276) limits enumeration to 50,000 files and ignores read errors. The [environment fingerprint](cited/d1fee4a8c1b4/crates/vepo-core/src/config.rs.txt#L406) hashes declared settings, platform and command, omitting tool versions and undeclared variables. Incomplete observations should disqualify reuse.
- Adding a second test changed the set of tests executed even though both invocations exited zero. [The check result](cited/d1fee4a8c1b4/crates/vepo-cli/src/verify_engine.rs.txt#L352) records richer evidence than [the comparison cell](cited/d1fee4a8c1b4/crates/vepo-cli/src/verify_engine.rs.txt#L704). Retain normalized test IDs, skips, setup failures and both candidate IDs before reducing the result.
- Repeated runs of identical inputs can help isolate flaky checks. Keep opaque shell output separate. A first implementation in `compare` would cover a different execution path from `vepo check`.

**Acceptance test.** Assert exactly four pricing disagreements in the negative control. Record both sides of each disagreement. Test file creation, directory changes, missing manifests, changed tools and different discovered test sets while executing every check.

## Implementation order

1. Start with advisory type previews for pinned, fully resolved TypeScript projects. The compiler gave an independent way to check the behavior.
2. Add queue rescue as a separate suggestion after a failed batch, once it uses the existing verifier. Keep the original queue decision visible.
3. Strengthen test provenance and independent replay before generating regression tests. In parallel, collect check reuse predictions and observed outcomes with no skipped checks.
4. Keep refactoring, routing and rollout decisions review-only until they pass the counterexamples above.

All seven supplied probes passed their stated examples. The findings concern limits of those examples and risks of extending the prototypes. The review did not change the seven Deltas or the source checkout.

