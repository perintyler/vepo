# dog-61: `perf_gate.py` can run a generated workload

Milestone C · plan phase 6 · was part of dog-31 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The adapter the generator needs: today the script builds its own fixture.

**Done when**

1. `perf_gate.py --workload <dir>` runs the command list of dog-60 against a release `vepo` and reports per-operation timings in its existing result format.
2. Without `--workload` every existing target, threshold and output is unchanged (same baseline file before and after).
3. A cargo test generates a small workload and runs it through the adapter end to end with a release build.

**Files.**
- May touch: `scripts/perf_gate.py`, `crates/vepo-cli/tests/perf_gate_workload.rs`, `changelog.d/dog-61.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/perf_gate_workload.rs`, `changelog.d/dog-61.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 150, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo build --release && cargo test -p vepo-cli --test perf_gate_workload`; `python3 scripts/perf_gate.py --baseline <saved>`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-60, dog-41

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-61.md`, in this pull request; the milestone's closing item compiles it.
