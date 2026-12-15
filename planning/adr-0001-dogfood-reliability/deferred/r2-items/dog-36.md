# dog-36: The lease daemon records checkpoints, syncs, autosaves, holds, and leased runs

Milestone B · plan phase 3 · was part of dog-17 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The daemon owns the events for everything that happens in a leased Slot, including the run a client executed there, so one leased run is counted once.

**Done when**

1. An explicit checkpoint, an autosave that saved something, and a `sync` that changed something each record one event with duration, counts, and journal-or-rescan with the fallback reason enum.
2. An idle autosave tick and a clean sync record nothing; a daemon idle for 100 ticks writes no event.
3. A hold starts: one `refused_save`. It changes version: one more. It is released: one `lease_checkpoint` with `override: true`. Not one per tick.
4. A leased run records one `run` event from the daemon with `parent_op` set to the client's `op_id` (sent in the request) and `peer_build` set to the client's build; the client records its `command` event and no `run`.
5. Daemon killed mid-checkpoint: earlier events read back and a restarted daemon appends.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-project/src/lease_client.rs`, `crates/vepo-cli/tests/events_lease.rs`, `changelog.d/dog-36.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/events_lease.rs`, `changelog.d/dog-36.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_lease`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-33, dog-24

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-36.md`, in this pull request; the milestone's closing item compiles it.
