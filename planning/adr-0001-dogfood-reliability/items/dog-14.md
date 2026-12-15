# dog-14: Every CLI command records one event with its outcome and duration

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `main()` wraps command dispatch: one `command` event per invocation with operation type, outcome, error category and total duration, tagged with the build identity from dog-01.

**Done when**

1. A successful `vepo new x` records one event of kind `command`, operation `new`, outcome `ok`, with a duration.
2. A failing command records outcome `error` and an error category from a closed enum (for example `head_moved`, `bulk_save_refused`, `conflict`, `not_found`, `io`, `other`); the error text is not stored.
3. The operation type is the subcommand name only: a test runs `vepo run x -- echo SECRET_ARG` and asserts `SECRET_ARG` is absent from the event files.
4. With the data directory unwritable, every command in the `agent_contract` suite still passes.
5. `vepo --version`, `help-all` and the `rg` shim record nothing.
6. A command killed by SIGKILL leaves no partial event that breaks later reads.

**Files.**
- May touch: `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_cli.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/instrument.rs, crates/vepo-cli/tests/events_cli.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_cli`; `cargo test -p vepo-cli --test agent_contract`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-13, dog-10

**Stop if.** Classifying errors needs typed errors that `anyhow` chains do not carry at `main()` (then propose the smallest set of marker types).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
