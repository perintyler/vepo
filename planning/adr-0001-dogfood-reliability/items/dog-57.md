# dog-57: A single background cleanup can be reserved, run, and recovered from

Milestone C · plan phase 5.2 · was part of dog-29 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The worker and its reservation, with no trigger yet.

**Done when**

1. `vepo gc --auto` (hidden) takes a cross-process reservation file, runs the ordinary `gc` (not `--all`, not `--prune-landed`) at low priority, records its start time, and releases.
2. Two started together: one runs, one exits 0 having done nothing.
3. A worker killed mid-run: the next one detects the stale reservation by pid and start time, and runs.
4. The worker never triggers another cleanup, and neither do `gc`, `gc --dry-run`, `stats`, the installer's smoke test, or the worker's own child processes (environment marker).
5. On lock contention with a writer it waits a bounded time and gives up cleanly.

**Files.**
- May touch: `crates/vepo-cli/src/auto_gc.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/auto_gc_worker.rs`, `changelog.d/dog-57.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/auto_gc.rs`, `crates/vepo-cli/tests/auto_gc_worker.rs`, `changelog.d/dog-57.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test auto_gc_worker`; `cargo test -p vepo-cli --test gc_destructive`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Deletes data. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Yes: nothing calls it yet.

**Depends on.** dog-56

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-57.md`, in this pull request; the milestone's closing item compiles it.
