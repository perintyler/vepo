# dog-22: `vepo stats --compare <sha> <sha>` and the Opportunities list

Milestone B · plan phase 4 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Compare two builds on like-for-like samples, and rank what to fix next.

**Done when**

1. `--compare A B` groups samples by operation, backend and workload-size bucket, and compares only groups present in both.
2. A group with fewer than 20 samples on either side is reported as insufficient data with both counts, and gives no percentage.
3. The same event set gives byte-identical `--json` output on repeated runs.
4. The default report's Change column compares the current build with the previous one by the same rule.
5. Opportunities lists at most three lines, ordered by a documented score: fallback share per language, any p95 regression over 10% with sufficient data, and reclaimable space over 1 GB.
6. An unknown sha is an error naming the builds that do have events.

**Files.**
- May touch: `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-cli/src/stats.rs`, `crates/vepo-cli/tests/stats_compare.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/stats_compare.rs, crates/vepo-cli/src/stats.rs, crates/vepo-cli/tests/stats_compare.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_compare`; `cargo test -p vepo-cli --test stats_compare`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-21

**Stop if.** Workload size is not derivable from recorded fields (then name the field dog-15 must add).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
