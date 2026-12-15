# dog-55: GC keeps what `undo` needs and deletes only after a complete mark

Milestone C · plan phase 5.2 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Preconditions for cleaning without being asked (finding 8).

**Done when**

1. GC roots include Deltas named by op-log entries younger than `undo_retention_days` (default 14, decision 14); `vepo undo` of a 13-day-old operation works after `gc --all`.
2. `--prune-landed` drops only refs that meet its landed rule and are not held, leased or the target of a pending recovery.
3. An unreadable Delta record during mark aborts the run with nothing deleted, in every mode.
4. Manual `vepo gc` behaviour is otherwise unchanged; `gc_destructive` passes.

**Files.**
- May touch: `crates/vepo-core/src/store.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/gc_roots.rs`, `changelog.d/dog-55.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/gc_roots.rs`, `changelog.d/dog-55.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test gc_roots`; `cargo test -p vepo-cli --test gc_destructive`; `cargo test -p vepo-core store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** GC reachability. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-54, dog-52

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-55.md`, in this pull request; the milestone's closing item compiles it.
