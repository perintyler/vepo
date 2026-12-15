# dog-35: A run reports what changed and how each edit was lifted

Milestone B · plan phase 3 · was part of dog-15 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Counts only: files added, modified, deleted; bytes; and per language, edits by tier.

**Done when**

1. A run that changes one function in a `.ts` file records one `declaration` edit for `typescript`.
2. A `.vue` fixture known to lift structurally records `declaration`; a second `.vue` fixture known to fall back records `line`. Blob-tier writes (binary, symlink) are counted as `blob`, outside coverage.
3. Added, modified and deleted counts and bytes equal what the test wrote; artifacts are not counted.
4. The payload is built by a function that takes the lifted ops and returns only counts and enums; a test passes ops with marker paths and keys and inspects the decoded event.
5. A refused save records one `refused_save` (reason, signal, counts) before the error returns.

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-project/src/run_metrics.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run_changes.rs`, `changelog.d/dog-35.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-project/src/run_metrics.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run_changes.rs`, `changelog.d/dog-35.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_run_changes`; `python3 scripts/perf_gate.py` before and after, on a release build, in the pull request. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (reads paths, emits counts). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-34

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-35.md`, in this pull request; the milestone's closing item compiles it.
