# dog-42: A stats reader computes windows and percentiles correctly

Milestone B · plan phase 4 · was part of dog-20 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The arithmetic, apart from the report.

**Done when**

1. Nearest-rank p50 and p95 match hand-computed values for 1, 2, 5, 20 and 101 samples.
2. Windows are half-open `[now - d, now)` against an injected clock; `--all` is unbounded.
3. Overhead per run is total minus execution, per event, then aggregated; a fixture where execution is 99% of the total shows a small overhead and a large total.
4. Events with unknown schema are counted and skipped.
5. Reading 200,000 events takes under 300 ms in release mode (ignored test, number in the pull request).

**Files.**
- May touch: `crates/vepo-core/src/stats.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-42.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/stats.rs`, `changelog.d/dog-42.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-32

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-42.md`, in this pull request; the milestone's closing item compiles it.
