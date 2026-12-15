# dog-52: `vepo note`, `vepo notes` and `vepo notes resolve`

Milestone C · plan phase 5.1 · was part of dog-25 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** One command to report friction.

**Done when**

1. `vepo note "text"` stores a note and prints its id; outside a repository it stores one with no repository.
2. `vepo notes` lists open notes of this repository, newest first; `--all-repos`, `--resolved`, `--since 7d`, `--json`.
3. `vepo notes resolve <id>`.
4. `note`, `notes` record no `command` event.
5. Listed in `help-all`.

**Files.**
- May touch: `crates/vepo-cli/src/notes.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/notes_cli.rs`, `changelog.d/dog-52.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/notes.rs`, `crates/vepo-cli/tests/notes_cli.rs`, `changelog.d/dog-52.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 150, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test notes_cli`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-51, dog-49

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-52.md`, in this pull request; the milestone's closing item compiles it.
