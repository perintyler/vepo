# dog-17: Preserving a checkout survives a kill at any point, and old recovery folders are reconciled

Milestone A · plan phase 2.2 · was part of dog-07 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `preserve_slot` writes an `intent` record (repository, base, Delta, reason) before it renames, and marks it `preserved` after. A reconciler pairs leftovers. Today a kill between rename and message leaves a folder nobody can attribute (finding 6).

**Done when**

1. Kill after intent, before rename: the next `reconcile` finds the checkout still in the pool and removes the intent.
2. Kill after rename, before `preserved`: `reconcile` finds the moved worktree and completes the record with base and Delta from the intent.
3. Disk full while writing the intent: the rename does not happen and the caller gets an error naming the Slot path.
4. A `.recovery-*/worktree` with no record (from the HEAD-movement fix) is adopted as `legacy` with unknown base and Delta; nothing infers them from the worktree's current HEAD.
5. `reconcile` is idempotent and safe to run from two processes.

**Files.**
- May touch: `crates/vepo-project/src/slot_head.rs`, `crates/vepo-core/src/recovery.rs`, `crates/vepo-cli/tests/recover_crash.rs`, `changelog.d/dog-17.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/recovery.rs`, `crates/vepo-cli/tests/recover_crash.rs`, `changelog.d/dog-17.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_crash`; `cargo test -p vepo-project slot_head`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-16

**Stop if.** `preserve_slot`'s callers cannot supply the Delta and base without changes outside these files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-17.md`, in this pull request; the milestone's closing item compiles it.
