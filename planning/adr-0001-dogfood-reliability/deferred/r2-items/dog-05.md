# dog-05: A collector computes the real incremental change set, and a burst window survives polling

Milestone A · plan phase 2.1 · was part of dog-03 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The four publishers save in different rhythms (once per run; every 15 s; every poll; every watcher batch). A shared collector compares pending writes with the projected Delta and returns the distinct added, modified and deleted source paths. A window accumulates them across saves so 3,449 files cannot pass as 182 batches of 19 (finding 3).

**Done when**

1. A write whose content equals what the Delta already projects is not a change; a Delta holding 5,000 files accepts a 3-file save.
2. Artifacts, `sync_files`, Slot metadata and dependency trees are excluded with the same classifier the publishers use; symlink and mode-only changes count as modified.
3. The window sums distinct paths saved to one Delta within `bulk_window_secs` (default 60); 3,449 files written 19 at a time, 100 ms apart, trip the guard no later than the batch that crosses 100.
4. The window resets when it expires with nothing held, and after a confirmed or overridden save; an override covers exactly the held set, identified by a version number that changes if a held path is edited again.
5. A later edit to a held path, a ref advance by another writer, and a HEAD move during confirmation each invalidate the pending approval.

**Files.**
- May touch: `crates/vepo-project/src/save_window.rs`, `crates/vepo-project/src/lib.rs`, `changelog.d/dog-05.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-project/src/save_window.rs`, `changelog.d/dog-05.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-project save_window`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-04

**Stop if.** The publishers' change sets cannot be expressed in one input type without copying file contents. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-05.md`, in this pull request; the milestone's closing item compiles it.
