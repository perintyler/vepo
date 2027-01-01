# What needs another review?
16 December 2026 · Private Vepo research · [Maintainer packet](REVIEW.md) · [Reproduce](REPRODUCE.md)

**Narrow. Keep the frozen patches and a small Git script. Hold the pool changes and keep verified publication disabled.** This replay found no repeated reduction in review work from an added index of unfinished versions. It did produce a specific new reason to request changes.

## The decision that changed

The C checkpoint had passed ten capture cases, fifteen warm pool cases and a 585-pass Mac workspace run. Its review still needed a different question. What happens when a new Delta is the first to touch a path edited since the previous job released its directory?

On an isolated rental I wrote fixture bytes to that path after Alpha released it. Beta reused the same directory, replaced the bytes and exited successfully. Neither saved line contained them. In reverse order, the earlier overlay record protected the edit and the command refused to start. A clean forward control succeeded. Both private `vepo compare` observations passed on separate trees containing the expected saved versions. They could not show what the reused directory had lost. [Probe and observations](evidence/probe.log) · [Inputs and limits](evidence/findings.md)

Require a guard on incoming destinations, even with no prior overlay and no Git base change. Keep draft #50's workspace work separate from the competing pool writer. The new 10a workspace publication fix arrived during the study. [A selective combination](evidence/follow.txt) is textually feasible and unbuilt. Full combinations remain blocked by [real conflicts](evidence/conflicts.txt).

## Did preserving unfinished work lower review effort?

Both fresh reviewers had the same unpublished snapshots, source and tests. One also had a generated table of overlap and test hints. [Independent blind scoring](adjudication/judge.md) gave both 12/12 broad decisions. The ordinary reviewer additionally traced a possible editor path that can save a link as a deletion. That finding is static. Both reviewers identified the incoming overwrite by the second round.

The strongest case for the table is that its reviewer designed the clearest discriminating experiment and used 19 shell batches versus 21. The entire difference occurred before that reviewer used the table. Both used six batches on each subsequent transition. [Plain Git and shell](tools/plain.sh) recovered the useful path and test signals. [Paired counts and effort](adjudication/results.md) · [Concern ledger](adjudication/ledger.tsv)

**Next decision.** Use a cheap script to retain parent, patch and test identity. Require evidence of the actual execution path before reusing any result. No approval automation or general product expansion on this evidence. A future trial would need prospective capture cost and actual reviewer effort. This was one agent replay with archived alternatives, no measured human time and one constructed intervention. The extra index was a script. Real Vepo operations were used only to check the risk after answers locked.

## What remains open • architectural hypothesis, untested

Both reviewers started with preserved snapshots. That comparison says little about whether Vepo could make a previously invisible edit reviewable at the instant a checkout replaces it. In the rental case, the last saved Alpha and the first saved Beta both looked right.

**Hypothesis.** On a supported filesystem, the writer could atomically exchange a prepared file with its destination, retain the displaced file until checked, and associate its type, mode and bytes with the outgoing and incoming version IDs. On a mismatch it could stop before launch and let a reviewer inspect or recover the extra version. An open writer can still change the displaced inode. This proposal would need explicit limits on what is recoverable.

**Small falsification test.** Replay two paths with a clean handoff and a same-size, restored-time edit injected after the final scan, finishing before replacement. Compare against Git plus a scripted typed manifest, a pre-write filesystem snapshot and the best ordinary lock or atomic backup available. Give both the same writer access, barriers and setup budget. Blind reviewers to the arm and ask them to identify the changed path, recover the exact bytes and decide whether to launch. Check against an independent record. Count setup, storage and review steps. Drop the Vepo-specific claim if the script matches recovery and decisions at equal or lower cost, or if Vepo loses an edit or blocks a clean handoff. A unique safe recovery warrants a prospective trial. The recommendation remains **narrow**.

[Protocol](protocol.md) · [Source inventory](inputs/manifest.tsv) · [Status](STATUS.md) · [Research journal](notes/log.md)
