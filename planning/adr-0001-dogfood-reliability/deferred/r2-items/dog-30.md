# dog-30: Append-only files and SQLite are measured against each other

Milestone B · plan phase 3 · was part of dog-12 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Test-only spike, as the plan asks. Two throwaway implementations under `crates/vepo-core/tests/`, one result, one decision recorded in the spec's drift log by the orchestrator (decision 4).

**Done when**

1. Both designs run: 1 writer × 10,000 appends; 8 processes × 1,000 appends with no loss; a 90-day range read over 200,000 events; a kill during append followed by a read.
2. The pull request states the numbers on the hosted Linux runner and on a Mac, and the rule used to choose: first, no loss and no corruption; then median append under 0.2 ms; then fewer files and no sidecars.
3. The losing design's code is not referenced from `src/`.

**Files.**
- May touch: `crates/vepo-core/tests/events_design.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`, `crates/*/src/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/tests/events_design.rs`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core --test events_design -- --ignored --nocapture`. Mac run, before merge, on a Mac with a scratch `HOME`: the same command.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-29

**Stop if.** Neither design meets the no-loss rule with 8 writers. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
