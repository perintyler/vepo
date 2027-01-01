# Seven Vepo experiments · readiness review

15 December 2026 · Git base `0c04464` · local synthetic research fixtures

Fresh reviewers were isolated from previous results and fix discussions. Each received only the relevant staged files and their stated purpose. Independent reviewers examined related probes together in some assignments. The resolution agents did not approve their own fixes. The earlier [17 findings](../blind-round2-20261215.JjLco9/review.md) and an additional clean-worker portability issue motivated the changes below. All reviewed files were compared byte-for-byte against their Vepo Deltas.

## Review coverage

| Experiment | Corrections and evidence |
|---|---|
| Queue rescue | Require an independent replay of a failed full batch before suggesting a subset. A PCX-only exit of 91 now stops the probe. Trial counts exclude these replays and independent confirmation. Preserve original refs and queue results. |
| Interaction tests | Compare the frozen old Delta as an explicit candidate. Require the candidate set, the synthetic base, exact external test rows, distinct matching log IDs, complete witnesses and exit codes. Exercise missing and substituted implementation and log evidence. |
| Type preview | Check static imports and missing side-effect imports. Distinguish sites by enclosing declarations. Ambiguous diagnostics, changed diagnostics at the same site and unresolved dependencies yield unknown. Compare virtual and disk compilers. |
| Live refactors | Require a real function body, reject conflicting provider edits and potential binding capture, and verify imported bindings. Refuse unrelated edits in the combined snapshot. The empty-module projection still returns unknown on the local Vepo build. A separate simulated readable projection exercises the other path. |
| Review routing | Use AST byte offsets for bodies and retain exact surrounding text. Exercise form feeds, typed signatures, unrelated keys and inline whitespace. Set Git author and committer identities in the temporary repository environment for clean workers. |
| Rollout paths | Execute each serialization and delivery in a separate process. A stateful reader cannot acquire state from an unrelated writer. A reader exception retains the offending payload and leaves other measurements intact. |
| Check reuse | Validate distinct pins, result types, input digests and discovered test outcomes before grouping. Check per-variant price and shipping values. Retain both sides of disagreements and always run every check. |

All Python probes refuse optimized execution at startup. Assertions remain enabled for every reported run.

## Follow-up blind review

- The reviewer covering queue rescue, review routing and check reuse found no remaining material issue in the documented fixtures. Extra tests exercised a passing replay, an unrelated exit 2, CRLF files, changed inline comments, an unowned correction, duplicate JSON keys, mistyped outcomes and an undiscovered test.
- Type preview passed all 108 comparisons across 27 variations of the same four views. The live refactor reviewer found an additional case in which an import assignment preserved a view of the old module object. A proposed rename compiled and changed a returned string from `approved` to `approved changed`. The regression now executes both versions and requires refusal. Only direct named imports are accepted, with an explicit five-file manifest.
- Interaction replay passed. The reviewer also suggested rejecting a row whose source ref matches the pin while its source ID differs. Both this condition and its regression are included. An independent search comparison on 10,000 generated rollout graphs found no discrepancy. A test coverage gap allowed a shared reader to pass the previous statefulness control. The order now puts the newer payload first so an implementation that reuses the reader would reveal itself.
- A new live migration reviewer found no remaining material issue. Valid dynamic imports and suppressed missing imports were refused. The README now explicitly identifies the restriction on ambient declarations as applying to the migration target.
- A separate fresh reviewer passed the revised interaction and rollout probes. The replay validator rejected 20 further malformed log cases, and the route search matched an independent search on 13,824 three-version cases. Both fresh reviews cover only the documented fixture scope.

## Live verification

The seven independent Vepo Deltas compose as `fb48f3d7c700` with 17 operations and zero conflicts. The probes ran in the synchronized Slots using Python 3.14.7 or TypeScript 5.9.3. The parent smoke check and all seven probes passed. Vepo’s repository checks ran formatting only because no Rust crates changed.

| Workspace | Delta prefix | Probe | Repository check |
|---|---|---|---|
| `codex-20261215-113638-75608` | `b8fe53490a9f` | [Passed](codex-20261215-113638-75608.live.log) | [Passed](codex-20261215-113638-75608.check) |
| `exp-check-reuse` | `50561ef5e46b` | [Passed](exp-check-reuse.live.log) | [Passed](exp-check-reuse.check) |
| `exp-interaction-tests` | `99f979bfead4` | [Passed](exp-interaction-tests.live.log) | [Passed](exp-interaction-tests.check) |
| `exp-live-refactors` | `9244d248f9fc` | [Passed](exp-live-refactors.live.log) | [Passed](exp-live-refactors.check) |
| `exp-queue-rescue` | `b6f1216e2c5c` | [Passed](exp-queue-rescue.live.log) | [Passed](exp-queue-rescue.check) |
| `exp-review-routing` | `10f66748d24e` | [Passed](exp-review-routing.live.log) | [Passed](exp-review-routing.check) |
| `exp-rollout-paths` | `38b674940e39` | [Passed](exp-rollout-paths.live.log) | [Passed](exp-rollout-paths.check) |
| `exp-type-preview` | `12bc7837a9ad` | [Passed](exp-type-preview.live.log) | [Passed](exp-type-preview.check) |

## Limits

The queue omits its original batch exit. An independent replay cannot expose every intermittent error. The type preview attributes errors only to supported sites and reports unknown when comparison is ambiguous. The live migration fixture cannot prove arbitrary runtime equivalence or discover files outside its fixed manifest. Rollout samples are evidence only for those samples and retention bounds. Check reuse remains observational, and no tests are skipped. No changes were made to the Rust CLI or projection engine.
