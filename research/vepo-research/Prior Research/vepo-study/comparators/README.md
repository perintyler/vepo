# Space-search comparators

Use the retained eight-axis oracle from `space/run-03/evidence.json`. Its SHA-256 is `93081bfc5bc6da275a588ea3f789f22edec9200268d04101a51719a32877c320` and its fixture commit is `9b92ccf3b0762942a3c27c1bab1ca56a63f31c72`. All axis IDs, masks, per-check verdicts and outcomes are in the evidence. The queue and watcher use Git `68ced4d352457ef5aaa01f86e7adf314d6c07bf2` and executable SHA-256 `0b71cf9abaa2d0dea863d96c516d82ea679f6bc2b49ac43b7f97e9d6b1cab5fb`. The failure-isolation scheduler replay follows Vepo Delta `44efe0a0e9b324689ccc3d93c08eca5cd72f30995d46e459aa718ace38493ad5`. The inspected source copies are in `pins/`.

From the investigation directory, with an unused output path:

```sh
python3 comparators/compare.py \
  --oracle space/run-03/evidence.json \
  --vepo ./vepo \
  --output comparators/reproduced
```

Omit `--vepo` for deterministic policy replay on the evidence file alone. Native queue invokes the saved input IDs in a SQLite backup of the disposable fixture. Native watcher requires the Delta's canonical repository root to match its own. It creates source-equivalent guarded Deltas in a separate private copy with the exact same Git base and verifier, and records every new ID in the report. The target-only repair predicts native outcomes from the corresponding original mask with the repair bit selected. Its moved Git commit and actual candidate IDs are in the report. The script leaves the original fixture and the Slot unchanged. An optional `--isolation-vepo` accepts an executable built from the isolation Delta. The reported isolation evidence uses policy replay because this run had no such executable.

## Result

| Approach | Purpose and coverage on this fixture |
|---|---|
| Exhaustive Vepo oracle | 256 masks, 192 executable checks, 576 predicate calls, 90 passing masks with 46 distinct passing source projections, 76 failed, 26 unknown, 64 structural conflicts |
| Factor projection and elimination | 32 materialized masks, 29 executable checks, 34 predicate calls and 45 separator cache states. Counted all 256 masks with the same outcome totals using the declared criterion scopes. Distinct-source weight counts a changed fact once even when two proposals carry it. |
| Generic Vepo experiment sampler | Native 37-mask budget, 219 untested, 24 pass, 4 fail, 1 unknown and 8 conflicts. Saw zero failures of the higher-order wire criterion and one adapter repair. |
| Queue | Eight native cohort/order reports match the source-policy replay. For full axis order it accepted mask 173 after 16 simulated distinct mask requests, including 4 structural conflicts. It found a passing subset with four distinct changed facts. Mask 237 passes with one additional fact and strictly contains 173. Reversing the input accepts 174, also with four facts. |
| Watcher | Checked the Cartesian product of declared alternatives. Four higher-order selections give two passes and two failures. Adding the repair role gives four passes. Adding telemetry instead gives two definite failures with an unknown predicate and two aggregate unknowns. A missing role yields no candidate. |
| Failure isolation | With budget 8 per failure, the two aliased higher-order failures schedule eight simulated requests over six distinct masks. Each baseline and one-omission result passes. With budget 2, each baseline and the first omission pass, with two omissions per parent unprobed. Neither budget tests adding the repair. |

The verified queue fast path tries the full set, then filters on solo success and bisects the remaining list in input order. When `modern`, `legacy` and `adapter` are queued together, the structural conflict triggers the fallback, the adapter fails solo, and the queue accepts only `modern`. Queuing the compatible `modern` and `adapter` pair directly accepts both. The reversed higher-order order also changes which passing pair is returned. These are counterexamples to an order-independent or globally maximal interpretation of the passing subset. The queue's incompatibility rows retain the exact accepted prefix. The replay's mask requests are counts of logical observations and are separate from the native reports.

A process exit code of 2 maps to `failed` in the native diagnostic watcher. The fixture records it as a semantic unknown and grants no passing credit. The mixed case continues to carry individual predicate verdicts in the oracle even when the aggregate exit is 1. In the isolation replay this exit-status mapping triggers probes for both kinds of nonzero exits. An infrastructure-level unknown does not start an investigation. The synthetic baseline test separately exercises the prototype's `baseline_inconclusive` branch, and a superseded-parent control records an in-flight omission as discarded. The prototype matches the parent key on both sides of a probe, including the omitted author, the profile and the target. Its bounded omission report answers a local diagnostic question and leaves choices requiring an added repair outside its search.

The wire alternatives conflict structurally at mask 3. The native watcher also checks the same four higher-order choices across a descendant target, a sibling target with the same tree, and a subsequent commit providing the repair. The same-tree moves retain outcomes while generating new target-bound candidate IDs. The target-only repair changes the modern-wire failures to passes. Candidates remain bound to saved author IDs. The native queue separately tests a Delta anchored on a Git sibling of the pinned queue target and refuses to auto-rebase it. Its base relation is `diverged` and its saved ID stays fixed.

Factor counts are exact here because the exhaustive oracle verifies the declared scopes, including the three-way failure, structural alternatives, and nonmonotone repair. Dropping consumer or repair from the wire scope changes 12 wire verdicts each. The projection relies on the trusted fixture verifier, source normalization and declared read scopes. The evidence does not establish the same scopes on new repositories, infer universal incompatibilities, or measure runtime, agent productivity or cost. The bounded sampler, queue, watcher, isolation and factor search perform different work. Their functional observation counts do not rank runtime or coordination costs.
