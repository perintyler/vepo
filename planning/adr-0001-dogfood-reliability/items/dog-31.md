# dog-31: Synthetic benchmark workloads are generated from recorded characteristics

Milestone C · plan phase 6 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `scripts/synth_workload.py` turns a `vepo stats --json` summary (file counts, change sizes, language mix, operation mix) into a synthetic repository and command script that existing benchmarks can run. No real project data is used.

**Done when**

1. Given fixture stats JSON and a seed, the generated repo has the requested file count and language mix within 5%, and is byte-identical for the same seed.
2. The generated command script runs to completion against a release `vepo`.
3. The generator's only inputs are the stats JSON and the seed (the test runs it with an empty home and no network).
4. The output plugs into `scripts/perf_gate.py` or `scripts/bench.py` by a documented flag, without editing either script.

**Files.**
- May touch: `scripts/synth_workload.py`, `crates/vepo-cli/tests/synth_workload.rs`, `crates/vepo-cli/tests/fixtures/synth_workload/**`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): scripts/synth_workload.py, crates/vepo-cli/tests/synth_workload.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test synth_workload`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-23

**Stop if.** Neither benchmark script accepts an external repo and command list without modification.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
