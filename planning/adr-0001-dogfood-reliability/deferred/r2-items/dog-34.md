# dog-34: An ordinary run reports six phases, on success and on failure

Milestone B · plan phase 3 · was part of dog-15 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `run_in_virtual_checkout` times projection, execution, capture, lifting, publication and teardown, and returns them even when it fails (today the outcome is built before unmount and errors return without it).

**Done when**

1. A `run` event has the six durations and the total; in a test with a 200 ms command their sum is within 10 ms of the total measured around the call.
2. A run whose command fails, and a run refused by a guard, still produce a `run` event with the phases reached.
3. Teardown is measured (the event is written after unmount).
4. `RunOutcome` gains fields with defaults only; `vepo-mcp` compiles unchanged.
5. `--no-capture` records zero lifting and publication time and still records the event.

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run_phases.rs`, `changelog.d/dog-34.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run_phases.rs`, `changelog.d/dog-34.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_run_phases`; `cargo test -p vepo-project`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-33

**Stop if.** Returning phases on the error path needs a change to `ProjectError`. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-34.md`, in this pull request; the milestone's closing item compiles it.
