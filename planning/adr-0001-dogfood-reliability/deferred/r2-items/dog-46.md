# dog-46: The report's storage section uses GC's own estimate

Milestone B · plan phase 4 · was part of dog-23 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The storage section of the model: totals and reclaimable per category, pending recoveries, user-level directories.

**Done when**

1. Reclaimable in the model equals `gc --dry-run --json` for the same repository, per category (ADR Done-when 10 is this equality plus dog-45's).
2. Pending recoveries are shown and never reclaimable.
3. Outside a repository the section holds only user-level directories: versions, events, recovery, notes.
4. Building the section deletes nothing and takes no exclusive lock (it calls `gc_candidates`).

**Files.**
- May touch: `crates/vepo-core/src/stats_storage.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-cli/tests/stats_storage.rs`, `changelog.d/dog-46.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/stats_storage.rs`, `crates/vepo-cli/tests/stats_storage.rs`, `changelog.d/dog-46.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 180, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_storage`; `cargo test -p vepo-cli --test stats_storage`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-45, dog-43

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-46.md`, in this pull request; the milestone's closing item compiles it.
