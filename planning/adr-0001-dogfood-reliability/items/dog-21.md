# dog-21: `vepo stats` prints the report, with windows, sections and JSON

Milestone B · plan phase 4 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `vepo stats` renders the model: default last 7 days; `--since <dur>`, `--all`; `--performance`, `--coverage`, `--safety`; `--json`.

**Done when**

1. `vepo stats` on a fixture event set prints the Usage, Performance, Declaration coverage, Reliability and Storage sections in the layout of the plan's illustrative output (golden test).
2. `--since 7d`, `--since 24h` and `--all` select the window; an unparseable duration is a usage error.
3. `--performance`, `--coverage` and `--safety` each print only their section.
4. `--json` prints the model from dog-20 and nothing else on stdout.
5. With no events it prints what is being recorded, where, and how to turn it off, and exits 0.
6. `vepo stats` itself records no `command` event (it would skew its own numbers).

**Files.**
- May touch: `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/stats_cli.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/stats.rs, crates/vepo-cli/tests/stats_cli.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_cli`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-20, dog-19

**Stop if.** The golden layout cannot hold real operation names within 80 columns.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
