# dog-24: `vepo stats --compare` and a short Opportunities list

Stats · r2 dog-49 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The flag, the Change column and three ranked lines.

**Done when**

1. `vepo stats --compare <a> <b>` renders dog-23's result as text and in `--json` (`comparison`).
2. The default report's Performance and Overhead rows gain a Change column from `current` against `previous`; with no `previous` the column is absent and one line says why.
3. Opportunities, in `opportunities`, at most three, by a fixed rule documented in one function: first, any language whose line-tier share of edits is over 20% with at least 20 edits, ordered by line-tier edit count; then any compared row slower at p95 with sufficient data, ordered by absolute microseconds added per week (difference × samples); then, if `large_saves` is non-zero, one line giving the count. Ties by key order.
4. A sufficient-data regression of 4% appears if it is in the top three by that rule; nothing is hidden by a percentage cut-off.
5. Golden text and JSON for a comparison fixture.

**Files.**
- May touch: `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/stats_compare.rs`, `crates/vepo-cli/tests/fixtures/stats/compare.golden.txt`, `changelog.d/dog-24.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/stats_compare.rs`, `crates/vepo-cli/tests/fixtures/stats/compare.golden.txt`, `changelog.d/dog-24.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 245, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_compare`; `cargo test -p vepo-core stats_compare`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-23, dog-22

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-24.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
