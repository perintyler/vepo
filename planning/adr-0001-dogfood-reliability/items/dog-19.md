# dog-19: Windows and percentiles are computed correctly

Stats · r2 dog-42 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The arithmetic, apart from the report.

**Done when**

1. Nearest-rank p50 and p95 equal hand-computed values for 1, 2, 5, 20 and 101 samples.
2. Windows are half-open `[now - d, now)` against an injected clock; `all` is unbounded. Durations parse as `<n>d` or `<n>h`.
3. Run overhead is `total - execution` per `run` event, then aggregated. Fixture: three runs with totals 10,050 / 10,060 / 10,070 ms and execution 10,000 ms each give an overhead p50 of exactly 60 ms.
4. Runs with `daemon_events: no` are aggregated separately from the rest.
5. The reader's skipped-unknown-schema count and the dropped-events counters are surfaced, not swallowed.
6. 200,000 events aggregate in under 300 ms in a release build on the owner's Mac (ignored test; number in the pull request).

**Files.**
- May touch: `crates/vepo-core/src/stats.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-19.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/stats.rs`, `changelog.d/dog-19.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 210, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-07

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-19.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
