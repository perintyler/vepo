# dog-20: The report model is a fixed, versioned type with a golden fixture

Stats · r2 dog-43 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** One JSON shape for the CLI, for agents and for later tooling. Types, units and nullability are fixed here (second review, finding 14).

**Done when**

1. Top level: `schema: 1`, `window` (start, end), `build` (current), `recording` (on or off), `instrumented_origins`, `data_quality` (events read, skipped, dropped, runs with `daemon_events: no`), then sections.
2. `usage`: commands, tool calls, active days, builds seen (sha, clean flag, event count). `performance`: a list of rows keyed by (operation, backend, slot state), each with samples, p50 and p95 in microseconds. `overhead`: the same keys, for `total - execution`. `coverage`: per language, counts per tier and `percent`. `reliability`: failures by `ErrorCategory` (from `command` and `mcp_tool` only), saves by outcome, `large_saves` (count with either flag). `storage`: latest sample and the oldest in the window, each field nullable. `comparison` and `opportunities`: present, empty until dog-24 and dog-25.
3. Small samples: a row with fewer than 20 samples has `p50: null`, `p95: null`, `insufficient: true` and its `samples`. A figure is never given for it.
4. `coverage.percent` = declaration / (declaration + line); `null` when that sum is zero (a blob-only language has counts and a null percent).
5. Zero events: a valid model; lists empty; nothing null that is declared non-null.
6. Rows are totally ordered by (operation, backend, slot state) tokens; object keys are in declaration order.
7. `crates/vepo-core/tests/fixtures/stats/model.golden.json` is the serialized model for a checked-in event fixture and clock; it is the fixture dog-23's rendering test also reads.

**Files.**
- May touch: `crates/vepo-core/src/stats_report.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-core/tests/fixtures/stats/events.fixture.json`, `crates/vepo-core/tests/fixtures/stats/model.golden.json`, `changelog.d/dog-20.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/stats_report.rs`, `crates/vepo-core/tests/fixtures/stats/events.fixture.json`, `crates/vepo-core/tests/fixtures/stats/model.golden.json`, `changelog.d/dog-20.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_report`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-19

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-20.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
