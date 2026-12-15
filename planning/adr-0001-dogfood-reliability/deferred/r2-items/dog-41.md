# dog-41: Recording overhead is measured per command, on and off, on a named runner

Milestone B · plan phase 3 · was part of dog-13 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The plan's budget is the median added time per command, not per event. `scripts/perf_gate.py` gains a paired measurement and a dirty-checkpoint workload.

**Done when**

1. `perf_gate.py --events-overhead` runs the same commands (`read`, `edit`, `run` of `true`, leased `run`, checkpoint of 20 dirty files) alternating `VEPO_EVENTS=off` and `on`, 200 pairs each, and reports the median difference per command.
2. Target: under 1 ms median added per command on the hosted `ubuntu-latest` runner and on the owner's Mac; the pull request carries both tables and the baseline file.
3. Existing targets and thresholds in the script are unchanged; the new mode is additive.
4. A cargo test runs the mode with 5 pairs to keep it working (no threshold asserted in CI).

**Files.**
- May touch: `scripts/perf_gate.py`, `crates/vepo-cli/tests/perf_gate_events.rs`, `changelog.d/dog-41.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/perf_gate_events.rs`, `changelog.d/dog-41.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 180, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo build --release && python3 scripts/perf_gate.py --events-overhead`; `cargo test -p vepo-cli --test perf_gate_events`. Mac run, before merge, on a Mac with a scratch `HOME`: the same `perf_gate.py` command.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-40

**Stop if.** The median is over 1 ms: stop and report the per-command table; do not raise the target. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-41.md`, in this pull request; the milestone's closing item compiles it.
