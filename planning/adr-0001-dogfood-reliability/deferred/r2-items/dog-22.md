# dog-22: `vepo recover diff <id>` shows exactly what a restore would bring back

Milestone A · plan phase 2.2 · was part of dog-09 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A filtered comparison of the preserved tree against the record's base, and a warning when the tree is another commit.

**Done when**

1. The comparison is by normalized path, mode, link target and bytes; output is vepo's own diff format (as `vepo diff`), not `git diff --no-index`.
2. Slot metadata, `sync_files`, artifacts and dependency trees are excluded; deletions, binary files, mode changes and symlinks are included.
3. If the preserved tree's HEAD differs from the record's base, the diff is prefixed with a warning naming both commits and the number of files that differ only because of that; `--json` carries the same as fields.
4. A `legacy` record with unknown base requires `--base <commit>` and says why.
5. `recover diff` never writes to the store.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/recover_tree.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_diff.rs`, `changelog.d/dog-22.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/recover_tree.rs`, `crates/vepo-cli/tests/recover_diff.rs`, `changelog.d/dog-22.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_diff`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Decides what restore imports. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-21

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-22.md`, in this pull request; the milestone's closing item compiles it.
