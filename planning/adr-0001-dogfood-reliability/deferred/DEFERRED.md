# Deferred from ADR 0001

On 2026-12-14 the owner cut ADR 0001 to collecting metrics. This file keeps what was planned and learned for the rest, so a later ADR does not start from nothing. None of it is scheduled.

## What is here

- [r2-items/](r2-items/): the 62 tickets of revision 2 (`7d62e6991`), unchanged. Their numbers refer to revision 2 only.
- [REVIEW-1-answer.md](REVIEW-1-answer.md): how revision 2 answered the first review.
- The two reviews themselves are comments on pull request #2: [first](https://github.com/perintyler/vepo/pull/2#issuecomment-7720452672), [second](https://github.com/perintyler/vepo/pull/2#issuecomment-7721166853). The second includes a per-ticket size estimate and a line-by-line audit of every Done-when line; read it before reusing any ticket.

## What was deferred

| Area | Revision 2 tickets | State |
| --- | --- | --- |
| Bulk-save guard | dog-02, dog-04 to dog-14 | Second review: partly fixed, with new blocking findings 1 to 5 |
| Recovery (`vepo recover`) | dog-15 to dog-24 | Findings 6 to 8 open |
| Installer | dog-25 to dog-27 | Finding 16 open |
| Storage estimate shared with GC ("reclaimable") | dog-44 to dog-46 | First review's finding 7 judged fixed by the second |
| Automatic GC | dog-54 to dog-58 | Findings 9 to 11 open |
| Weekly review script, synthetic workloads | dog-59 to dog-61 | Needs report fields that do not exist yet |
| Slot rebuild reasons; recovery events; MCP read tools | parts of dog-38, dog-40, dog-53 | — |

## Decisions the owner already made, for when the guard returns

- Count changes **per session** (one run, one lease daemon's lifetime, one `open`, one mount), reset only by a confirmed save. No time window: 99 files every 61 seconds beats a 60-second window.
- **Refuse writable sessions** on backends that cannot keep refused work (FSKit, lazy Slots, VM, remote, plugins) until each has durable holds.
- A client **refuses to save through a lease daemon that lacks the guard**. The second review showed this needs a safe way to retire such a daemon first: telling the user to `lease end` either saves unguarded or discards the only copy.

## What the two reviews established about the code

These are facts about `main`, worth more than the tickets:

1. A Slot's files are saved into a Delta by four publishers: `run_in_virtual_checkout`, the lease daemon's `do_checkpoint`, the `vepo open` loop and the mount loop. Daily clients mostly use the second: leased runs from the CLI and from MCP run in the live Slot and then ask the daemon to checkpoint, and the daemon also autosaves every 15 seconds.
2. A guard therefore belongs in the daemon as much as in `vepo run`, and a threshold applied per save is defeated by small frequent saves.
3. The lease wire has no version, no typed refusal and no way to tell a daemon's build; an unknown op gets a specific `ok: false` reply that can be told apart from a transport failure.
4. A lease daemon started by an older binary keeps running, and autosaving, after an upgrade.
5. `preserve_slot` renames a checkout aside and records nothing; FSKit mounts and lazy Slots cannot be preserved by rename at all.
6. Named Delta creation goes through an upsert; there is no create-only primitive.
7. `vepo gc`'s roots are refs; `vepo undo` can need a Delta that only the op log names, with no expiry.
8. The store's dry run takes the exclusive lock and reports zero bytes; the CLI computes its own figures.

## Design ideas reached after the second review, not in any ticket

Sketched for a revision that was not written once the scope changed:

- **Land the guard dormant, then switch it on** in one item after recovery and the matrix proof exist (ork R6's 2a/2b pattern), so no intermediate state discards work on purpose.
- **Retire an old lease by freezing it:** `SIGSTOP` the daemon (its pid is in `LeaseMeta`), copy the Slot's changes into a recovery record, verify the copy, then kill the daemon. Never send it `end`.
- **One pointer for the installer:** `~/.local/bin/vepo` set once to `<data>/current/bin/vepo`; only `current` changes, by one rename, with a history file appended and synced first so an interrupted switch can be repaired.
- **Write the recovery intent before the rename and never remove it while the Slot still holds bytes;** have the Slot allocator and the sweepers reconcile recovery state before they reuse or delete anything, so a stale record cannot pin the pool and a dirty Slot cannot be wiped.
- **Bind a restore's approval to a digest** of the frozen tree, and require an explicit flag to import a tree that sits on another commit.
- **Put the thresholds, signals and refusal reasons in `vepo-core`**, below the guard, the lease wire and recovery.

## What the metrics will tell you about all this

`vepo stats` will report how many saves exceed 100 changed or 50 deleted files, from which publisher, and how often saves fail or are refused for a moved HEAD. That is the evidence for whether a guard is worth its cost, and where it must sit.
