# dog-26: `vepo note`, `vepo notes` and `vepo notes resolve`

Notes · r2 dog-52 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** One command to write down friction.

**Done when**

1. `vepo note "text"` stores a note for the current repository and prints its id; outside a repository it stores one with no store id. Empty text, or text over the limit, is a usage error.
2. `vepo notes`: open notes of this repository, newest first. `--resolved` includes resolved ones; `--all-repos` lists every note; `--since <dur>`; `--json` (`schema: 1`, `notes: [...]`).
3. `vepo notes resolve <id>` prints `resolved` or `already resolved`; unknown id exits non-zero.
4. `note` and `notes` are excluded from `command` events and appear in `help-all`.
5. `vepo notes` writes nothing (same before-and-after snapshot check as `vepo stats`).

**Files.**
- May touch: `crates/vepo-cli/src/notes.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/notes_cli.rs`, `changelog.d/dog-26.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/notes.rs`, `crates/vepo-cli/tests/notes_cli.rs`, `changelog.d/dog-26.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 165, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test notes_cli`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Takes free text and a cross-repository selector. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-25, dog-24

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-26.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
