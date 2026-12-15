# dog-17: The lease daemon and live mounts record checkpoints, fallbacks and refused saves

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Long-running processes record one event per checkpoint and per sync (duration, counts, rescan fallback reason) and one per refused or held save.

**Done when**

1. A lease checkpoint records duration, files lifted, and whether it used the watcher journal or a full rescan, with the fallback reason enum.
2. A held bulk save or HEAD move in a mount records one `refused_save` event when it starts, not one per poll.
3. A daemon running for an hour with no changes records no events (no heartbeat noise).
4. Killing the daemon mid-checkpoint leaves the event store readable.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/tests/events_lease.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/events_lease.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_lease`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-14

**Stop if.** Recording from the daemon's hot loop measurably slows checkpoints (compare `perf_gate.py` checkpoint target before and after).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
