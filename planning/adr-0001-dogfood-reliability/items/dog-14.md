# dog-14: A leased run is one `run` event from the client, linked to the daemon's save

Producers · r2 dog-36 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** For a leased run the client executes the child and the daemon saves. The client records the `run`; it passes its `op` so the daemon's `save` links back. One run is never counted twice.

**Done when**

1. `vepo run` with an active lease records: one `command`, one `run` (leased, with sync time as projection, the child's execution time, and the checkpoint round trip as publication), and the daemon records one `save` whose `parent_op` is the run's `op`.
2. The checkpoint request gains an optional `op` field. A daemon built before this item ignores it (byte fixture of the old request form still parses in the new daemon; the new request parses in a daemon built at `e0d2e0c`, tested with that binary).
3. The client learns whether the daemon reports events from an optional field in the reply; absent means no. `run.daemon_events` is `no` then, and stats can exclude or separate those runs.
4. A leased run whose child fails, whose sync fails, or whose checkpoint reply is lost each record exactly one `run` with the matching exit class, and no second `run` when the client falls back to the ordinary path.
5. `--no-capture` with a lease: one `run`, capture off; no `save` is expected from the daemon for it.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-project/src/lease_client.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_leased_run.rs`, `changelog.d/dog-14.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_leased_run.rs`, `changelog.d/dog-14.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_leased_run`; `cargo test -p vepo-project lease_client`; `cargo test -p vepo-cli --test agent_contract`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-13

**Stop if.** The bug-fix pull request for capture-off leased runs changes this path: rebase on it first. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-14.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
