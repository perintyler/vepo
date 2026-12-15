# dog-47: `vepo stats` prints the report

Milestone B · plan phase 4 · was part of dog-21 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Rendering only: the model comes from `vepo-core`.

**Done when**

1. A golden file, checked in, fixes the text layout for a fixture event set at a fixed clock and 80 columns.
2. `--since <dur>` (`7d`, `24h`), `--all`; `--performance`, `--coverage`, `--safety`, `--storage` print one section.
3. `--json` prints exactly the model.
4. No events: text says what is recorded, where, and how to turn it off; `--json` prints the empty model. Recording off: it says so.
5. `vepo stats` and its storage section write nothing (data directory hashed before and after) and start no cleanup.
6. Listed in `help-all`.

**Files.**
- May touch: `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/stats_cli.rs`, `crates/vepo-cli/tests/fixtures/stats/default.golden.txt`, `changelog.d/dog-47.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/stats_cli.rs`, `crates/vepo-cli/tests/fixtures/stats/default.golden.txt`, `changelog.d/dog-47.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_cli`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-46

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-47.md`, in this pull request; the milestone's closing item compiles it.
