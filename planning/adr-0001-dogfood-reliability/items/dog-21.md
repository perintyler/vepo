# dog-21: `vepo recover discard <id>` deletes only what the record owns

Milestone A · plan phase 2.2 · was part of dog-08 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The one command that deletes recovery data.

**Done when**

1. It asks at a terminal and requires `--yes` otherwise.
2. Before deleting it verifies the location is inside a known pool or the data directory, is a recovery location (not a live Slot, not a repository), and matches the record; a `legacy` record requires `--yes --legacy`.
3. It refuses a `held` record whose daemon is alive.
4. `discard` and `restore` on one id are serialized by a lock; the loser gets a typed error.
5. A kill mid-delete leaves a record in state `discarding` that the next `discard` completes; it is never listed as restorable.
6. Unknown id: error, nothing deleted.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-core/src/recovery.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_discard.rs`, `changelog.d/dog-21.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/recover.rs`, `crates/vepo-core/src/recovery.rs`, `crates/vepo-cli/tests/recover_discard.rs`, `changelog.d/dog-21.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 180, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_discard`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Deletes data. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-20

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-21.md`, in this pull request; the milestone's closing item compiles it.
