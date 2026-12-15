# dog-15: A run records its phases, its change counts and how each edit was lifted

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `run_in_virtual_checkout` times projection, execution, capture, lifting, publication and teardown, and counts files added, modified and deleted, bytes processed, and declaration-level against line-anchored edits per language. This is what separates the user's command time from vepo's overhead.

**Done when**

1. `RunOutcome` carries the six phase durations; their sum is within 5% of the measured total in a test.
2. A `run` event stores execution time separately, so overhead = total - execution is computable from one event.
3. A run that edits one TypeScript function and one `.vue` file records one declaration-level edit for `typescript` and one line-anchored edit for `vue`; language is a closed enum derived from the extension, never the file name.
4. Counts of added, modified, deleted files and bytes processed match the files the test wrote.
5. A refused save (HEAD moved, bulk save) records a `refused_save` event with the reason enum.
6. `--no-capture` runs record zero lifting time and zero changes.

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/instrument.rs, crates/vepo-cli/tests/events_run.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_run`; `cargo test -p vepo-project`; `python3 scripts/perf_gate.py` on a release build (no target regresses). Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-14

**Stop if.** `vepo-mcp` must change to compile (it reads `RunOutcome`): the new fields must be additive with defaults; if they cannot be, stop.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
