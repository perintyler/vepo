# dog-49: `vepo stats --compare` and the Opportunities list

Milestone B · plan phase 4 · was part of dog-22 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The CLI flag, the Change column, and a ranked list with a documented score.

**Done when**

1. `--compare <sha> <sha>` renders dog-48's result; 7-character prefixes are accepted when unambiguous.
2. The default report's Change column uses the same rule with `current` and `previous`.
3. Opportunities: up to three lines from fallback share per language, p95 regressions with sufficient data, and reclaimable space. The score formula and its constants are in one documented function; there are no cut-offs that hide a real regression (a sufficient-data 4% regression can be listed).
4. Ties are broken by a fixed order; output is deterministic.
5. The opportunities are in `--json`.

**Files.**
- May touch: `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/stats_compare.rs`, `changelog.d/dog-49.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/stats_compare.rs`, `changelog.d/dog-49.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_compare`; `cargo test -p vepo-core stats_compare`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-48, dog-47

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-49.md`, in this pull request; the milestone's closing item compiles it.
