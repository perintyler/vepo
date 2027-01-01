# Does comparing behavior improve review?

16 December 2026 UTC · [Open the interactive review](review.html) · [Reproduce the study](REPLAY.md) · [Original pilot](../../plans/2026-12-16-graph-intelligence/PILOT.md)

**Keep this as an optional script.** On the three real tasks, Git and Vepo returned the same evidence for every one of 16 views, including fresh replay. The clearest benefit was distinguishing a pre-existing failure from a regression caused by the proposed edit. We have no evidence here that product integration would change a maintainer's decision or save time.

## What the full candidate concealed

| Task | Full candidate alone | What the other views showed | Decision supported |
|---|---|---|---|
| [Packaging #1241 and #1242](out_field/hash.jsonl) | Both published hash tests pass and an invalid pre-release letter raises InvalidVersion. | Remove the cache repair and both tests raise AttributeError. The base does too. Validation alone fixes the exception for the invalid letter. Cache repair alone restores hashing. | A release requiring hashability needs the repair. Do not blame the validation edit for the earlier failure. |
| [Vepo plans policy](out_field/plans.jsonl) | The top-level plans folder is ignored. | Both spellings pass. Only the recursive rule hides pkg/plans/a.md. An independently written /plans/** rule agrees with the root-only policy on all sampled paths. | The Slot proposes /plans/. The existing local plans/.gitignore keeps the primary directory ignored. The user's request concerned the repo's plans folder. No approval of nested policy or a test was inferred. |
| [Packaging #1319 and #1297](out_field/independent.jsonl) | Invalid version inputs raise InvalidVersion and relative file URLs are rejected. | The version edit alone changes the exception on None, 1 and a bytestring. URL behavior stays equal to the base on four probes. The URL fix changes only its own sampled outcomes. | These checks support releasing version validation independently. |

Packaging uses historical source changes reconstructed on a common parent. Only the relevant source files are varied. The hash check uses both functions from upstream's test file verbatim, with explicit imports. The other checks are independent probes, including successful inputs. These are bounded examples. No whole-project test suite or claim about upstream release decisions is implied.

## Did seeing an example matter?

The [selection](selection.md) and [initial judgments](review-before.json) preceded the runs. Two AI reviewers gave [follow-up judgments](review-after.json) with opposite task order. The operator knew the historical regression. We collapsed identical output into one summary per task and reversed the anonymous labels. This cannot separate method effects. The initial judgments used task descriptions. The logged full-only attempts supply a technical baseline, with no randomized human control group.

| Task | Reviewer 1 | Reviewer 2 | Proposed test |
|---|---|---|---|
| Ignore policy | Keep root only | Keep root only | Both requested a separate regular-file case. The research directory rule deserves independent review. |
| Version | Allow separately with more confidence | Allow separately | One accepted. One would also check relative URLs. The other warned about freezing unrelated behavior. |
| Hash | Defer → reject validation alone for a release requiring hashability | Continue holding validation alone | One accepted. One would split dictionary and set checks so the first exception cannot mask the second. |

One of six judgments moved from undecided to a definite hold. No one reversed an implementation preference. Two test proposals were accepted as presented, four needed edits and none was rejected. Reported effort was low on five decisions and low to moderate on one. The shared-file warning and unrelated URL behavior were weak signals. No human post-review, maintainer test acceptance, independent human timing or adoption evidence was collected. A sensible next trial would use a pending release decision with a maintainer who has already recorded their choice and can accept, revise or discard the resulting test.

## Calibration with fictional code

- **Removal.** [Nine dashboard views](out_cal/dashboard.jsonl) include the full set and all four single omissions. Full takes 6 simulated requests against a limit of 8. Without batching it takes 12 for identical page and panel coverage. Omitting prefetch takes 3 because the second page disappears. The other omissions take 4 each. These results concern source recomposition. Live data rollback is outside scope.
- **Repair.** [All 16 subsets](out_cal/invoice.jsonl) of T (tariff), C (ceiling), A (adjustment) and E (enable) were executed. T charges 3 instead of 6 at 60,001 ms. TC and TAE are the only inclusion-minimal successes in this set under the fixed example and seven independent prices. Every proper subset failed. The special case TX passes the donor test and fails independent prices. TD deletes the in-tree copy but still fails the external test. TI cannot import and remains unknown.
- **Choice.** Among TC, TAE, CL and L, grouping by both outputs on 11 public inputs yields two groups. We use the smallest worst-case survivor count, preferring at least one completed second and then shorter durations. At 1,001 ms the shared meter shows 2 and local billing shows 1. Both charge 3. This invented scenario tests the mechanism. The display choice stays open.
- **Limits.** The [independent implementation](heldout.py) matches local billing on every sampled input. An intentionally wrapping implementation O also passes the one-second patch. At 86,400,001 ms it displays 0 while L displays 86,400. The seven additional durations and six extra path examples were collected in the same invocation and excluded from selection. This is a procedural holdout. The author could see the implementation, and O is a constructed counterexample. Tests were generated for all offered answers before the fresh replay. Saving a review selects those recorded results without running code.

## Cost and integrity

| Real tasks only | Executions | Attempt time | Pin setup |
|---|---:|---:|---:|
| Ordinary full view | 3 | 0.54 s | — |
| Git script | 32 | 5.95 s | 0.25 s |
| Vepo adapter | 32 | 6.44 s | 0.14 s |

[Accounting](cost.json) sums logged attempts, excluding compilation, repository setup, report generation and review. Each attempt includes a shared Vepo status guard, even on Git and ordinary trials. Each pair used the same examples, proposal bytes, repeat budget and fresh directories. The host began each batch below 1.5 one-minute load and reached about 1.71 during the real batch. Per-attempt load is in the logs. A single shared-host run with these common costs cannot establish comparative speed. Remove the shared CLI dependency and repeat on a quiet host before any performance claim.

The 67 real and 128 synthetic executions all matched the expected source manifests. Four synthetic TI executions were intentional import errors. The [offline audit](audit.py) checks attempt counts, original check and proposal digests, observed outputs, identity consistency and repeat agreement. [Negative controls](controls/negative.json) caught a changed mode, symlink target, mixed source, missing file, moved sibling and conflicting edits. The first auxiliary control combined a conflict before checking the moved sibling. Vepo retained a conflicted trial, so the global status check stopped it. We separated those checks and confirmed both refusals. No real task was retried.

The [Git route](pilot.py) uses temporary indexes, commit objects and merge-tree. The Vepo route uses immutable Delta IDs, compose and a [small Rust reader](view.rs) over a fresh base export. Both need the external checks, selection logic, source verification and review UI. The prototype adds Delta management and a reader that understands edits and deletions for these fixtures. No Slot was reused for an experiment. This evidence cannot certify Slot recovery or arbitrary untrusted code.

All experimental execution ran on the existing rental. No new infrastructure, cloud spend, production changes or publication. The rental's 1.1 GB study directory was deleted at 03:54:11 UTC. No active study leases remained.
