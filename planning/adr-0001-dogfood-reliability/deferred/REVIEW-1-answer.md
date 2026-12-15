# Answer to the review of revision 1

Review: [comment on pull request #2](https://github.com/perintyler/vepo/pull/2#issuecomment-7720452672), `CHANGES NEEDED at b3786dabe`, 15 blocking findings. Revision 2 is the answer. It has not been reviewed.

## What was checked before accepting the review

Seven of its claims were read in the code at `e0d2e0c` and hold: the CLI and MCP leased-run fast paths bypass `run_in_virtual_checkout`; MCP's leased run sends `checkpoint` with `capture` false and loses the refusal reason; autosave calls `do_checkpoint`; the orphan path retries `end` without capture; `vepo open` discards the result of `cas_ref` and lifts before the lock; the store's dry run takes the exclusive lock; the FSKit projector returns no Slot lock. The rest of the review's code citations were taken as given and are marked `[review]` in [MODULE-MAP.md](MODULE-MAP.md).

## Findings and where each is answered

| # | Finding | Answer | Items |
| --- | --- | --- | --- |
| 1 | Leased runs skip the run guard; MCP can publish with capture off and loses the refusal | The guard lives in the daemon; clients carry a typed refusal and a one-save approval; capture off publishes nothing; a test table over lease × client × capture × threshold × HEAD | dog-06, dog-07, dog-08, dog-11 |
| 2 | A refused checkpoint can still lose its files; old daemons cannot guard | Refused, unsupported and transport failure are distinct replies; no retry or discard after a refusal; held paths are not overwritten by sync; a client will not save through a daemon without the capability (decision 10). `vepo read` stays read-only (decision 12) | dog-06, dog-07, dog-08, dog-09 |
| 3 | Thresholds per save are defeated by polling | A collector of distinct changes against the projected Delta and a 60-second window with a versioned held set; drain on exit; thresholds load through a loader that fails closed | dog-04, dog-05, dog-12, dog-13 |
| 4 | Open and mount publish outside the lock; GC can sweep | Fixed first, as an existing defect, with barriers; the same barriers drive the destructive suite | dog-03, dog-54 |
| 5 | Which refused work reaches recovery is undefined; FSKit and dying daemons lose it | A disposition table in the spec (decision 5); FSKit copies before teardown (decision 11); a held lease writes a record from the first refusal | spec section 4, dog-18, dog-19 |
| 6 | Recovery is not durable, repo-bound or create-only | Intent before rename and a reconciler; records bound to repository and base; `create_ref_if_absent`; foreign-HEAD trees need an explicit flag; discard validates what it deletes; legacy records never get an inferred base | dog-15, dog-16, dog-17, dog-21, dog-22, dog-23 |
| 7 | The GC estimate contract does not exist | A read-only candidate computation shared with the sweep; byte categories; equality on a quiescent store | dog-44, dog-45, dog-46 |
| 8 | Automatic GC: undo, landed refs, budget, recursion | Op-log entries within 14 days are roots (decision 14); mark must complete before deletion; the byte budget is dropped; a reservation; no recursive trigger; a positive deletion control | dog-54, dog-55, dog-56, dog-57, dog-58 |
| 9 | Event contract and consumers out of order; build id in the wrong crate | `BuildId` in `vepo-core`; the schema item precedes every producer; exits are instrumented; one owner per event; slot events after lease events | dog-01, dog-29, dog-33 to dog-40 |
| 10 | Privacy must be tested where fields are built | Schema types cannot hold strings; a keyed id with its own key; marker tests through each real writer on decoded and raw bytes; a broken config turns recording off | dog-29, dog-31, dog-32, dog-33, dog-35, dog-39, dog-40 |
| 11 | Benchmarks measure the wrong thing | Paired on/off per command on a named runner; a dirty-checkpoint workload; a workload adapter in `perf_gate.py` | dog-41, dog-61 |
| 12 | Installer proof must cover the real transition | Three items: stage; switch with no absence window, history, rollback; inventory of stale daemons and pinned integrations. Mac runs before merge | dog-25, dog-26, dog-27 |
| 13 | Two fixture globs did not exist | Fixture files are named one by one and marked new | dog-47, dog-59, dog-60 |
| 14 | CLI and MCP footprints incomplete | `main.rs` is in every item that adds a subcommand or flag; the MCP item includes `e2e.rs` and asserts 24 tools; the schema catalog test lives with the schema; proof of ADR lines goes in the closing pull request's body | dog-20 to dog-23, dog-29, dog-49, dog-53, dog-62 |
| 15 | Report contract undefined before parallel work | The model is one item in `vepo-core` with every later field declared; compare comes after storage; build selection, buckets, clock and ties are specified; the weekly script asks for its seven-day windows explicitly | dog-43, dog-46, dog-48, dog-49, dog-59 |

Also taken: the wave-1 harness (dog-02); dog-10 in revision 1 now depends on a restore (dog-24 after dog-23); two reviews added for recovery records, the destructive suite, the MCP tools and every payload-building item; Mac runs before merge where R5 asks; the mid-plan audit; the corrections to the module map.

## Where revision 2 does not follow the review

- **Docs per pull request.** The review prefers fragments plus the relevant docs in each pull request. Revision 2 takes fragments for the changelog but keeps user docs in one closing item per milestone, because every item writing `docs/DOGFOOD.md` would serialize all 62. This is decision 1 and remains a departure from the plan.
- **Line estimates.** The review's figures decided the splits. The new estimates are still judgments, not measurements.
- **Days.** The review asked for a re-estimate. The ledger gives the size (about 12,000 lines, 62 pull requests) and declines to convert it to days.

## Old to new

| Revision 1 | Revision 2 |
| --- | --- |
| dog-01 | dog-01 |
| dog-02 | dog-25, dog-26, dog-27 |
| dog-03 | dog-04, dog-05 |
| dog-04 | dog-10, dog-11 |
| dog-05 | dog-08, dog-09 |
| dog-06 | dog-12, dog-13, dog-14 |
| dog-07 | dog-16, dog-17 |
| dog-08 | dog-18, dog-20, dog-21 |
| dog-09 | dog-15, dog-22, dog-23 |
| dog-10 | dog-24 |
| dog-11 | dog-28 |
| dog-12 | dog-29, dog-30, dog-31 |
| dog-13 | dog-32, dog-41 |
| dog-14 | dog-33 |
| dog-15 | dog-34, dog-35 |
| dog-16 | dog-38 |
| dog-17 | dog-36, dog-37 |
| dog-18 | dog-39 |
| dog-19 | dog-40 |
| dog-20 | dog-42, dog-43 |
| dog-21 | dog-47 |
| dog-22 | dog-48, dog-49 |
| dog-23 | dog-44, dog-45, dog-46 |
| dog-24 | dog-50 |
| dog-25 | dog-51, dog-52 |
| dog-26 | dog-53 |
| dog-27 | dog-54 |
| dog-28 | dog-56 |
| dog-29 | dog-57, dog-58 |
| dog-30 | dog-59 |
| dog-31 | dog-60, dog-61 |
| dog-32 | dog-62 |
| (new) | dog-02, dog-03, dog-06, dog-07, dog-19, dog-55 |
