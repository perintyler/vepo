# dog-03: One pure function decides whether an incremental save is a bulk save

Milestone A · plan phase 2.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A `save_guard` module takes the counts of one incremental save (newly changed files, deleted files, tracked files) and the thresholds, and returns allow or needs-confirmation with the signal that tripped. All four write-back paths will call this one function, so they cannot drift apart.

**Done when**

1. 100 or more newly changed files in one save returns needs-confirmation; 99 returns allow.
2. 50 or more deleted files in one save returns needs-confirmation; 49 returns allow.
3. 25% or more of tracked files changed returns needs-confirmation only when at least 20 files changed.
4. Counts are of the increment: files already in the Delta with unchanged content do not count, so a Delta that already holds 5,000 files accepts a 3-file save.
5. Thresholds come from `[safety]` in `vepo.toml` (`bulk_changed_files`, `bulk_deleted_files`, `bulk_changed_percent`, `bulk_percent_min_files`); absent keys give the defaults above; a threshold of 0 is rejected with an error, not treated as off.
6. The result names the signal and both numbers (for the message and, later, the event).

**Files.**
- May touch: `crates/vepo-project/src/save_guard.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-core/src/config.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-project/src/save_guard.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-project save_guard`; `cargo test -p vepo-core config`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Safety boundary (decides what may enter a Delta). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** Counting tracked files at the Delta's base costs more than about 1 ms on the Linux kernel fixture: report the cost before choosing a cached count.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
