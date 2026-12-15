# dog-25: `vepo note` records friction in one command; `vepo notes` lists and resolves

Milestone C · plan phase 5.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Notes are stored under the data directory, apart from events, with the user's text. Each note links to the most recent operation id in that repo when there is one.

**Done when**

1. `vepo note "text"` stores the note and prints its id; it works outside a repository.
2. `vepo notes` lists open notes, newest first; `--since 7d`, `--all` (includes resolved), `--json`.
3. `vepo notes resolve <id>` marks it resolved; an unknown id is an error.
4. A note made within 10 minutes of an operation in the same repo carries that operation's opaque id and kind; otherwise none.
5. Note text never appears in the events directory (test greps for a marker).
6. `VEPO_EVENTS=off` does not disable notes: the user typed them on purpose.

**Files.**
- May touch: `crates/vepo-core/src/notes.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-cli/src/notes.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/notes_cli.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/notes.rs, crates/vepo-cli/src/notes.rs, crates/vepo-cli/tests/notes_cli.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core notes`; `cargo test -p vepo-cli --test notes_cli`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-22

**Stop if.** Two clap subcommands `note` and `notes` collide with an existing alias.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
