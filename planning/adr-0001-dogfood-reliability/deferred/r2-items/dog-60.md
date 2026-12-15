# dog-60: Synthetic workloads are generated from the report's workload section

Milestone C · plan phase 6 · was part of dog-31 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `scripts/synth_workload.py` builds a repository and a command list from bucketed characteristics and a seed.

**Done when**

1. Inputs are the `workload` section of `vepo stats --json` and a seed; nothing else is read (the test runs it in an empty directory with `HOME` unset and a network-less namespace where available).
2. The generated tree's file count and per-language share are within 5% of the bucket midpoints, rounded to whole files.
3. Same input and seed: the working tree files and the command list are byte-identical (Git object ids and timestamps are excluded from the comparison and fixed by the script anyway).
4. The command list uses only `vepo` subcommands and `true`/`sh -c` edits, in the recorded operation mix.

**Files.**
- May touch: `scripts/synth_workload.py`, `crates/vepo-cli/tests/synth_workload.rs`, `crates/vepo-cli/tests/fixtures/synth_workload/stats.json`, `changelog.d/dog-60.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `scripts/synth_workload.py`, `crates/vepo-cli/tests/synth_workload.rs`, `crates/vepo-cli/tests/fixtures/synth_workload/stats.json`, `changelog.d/dog-60.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test synth_workload`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-49

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-60.md`, in this pull request; the milestone's closing item compiles it.
