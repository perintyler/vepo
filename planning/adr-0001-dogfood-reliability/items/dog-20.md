# dog-20: A stats library turns events into a report model with tested percentiles

Milestone B · plan phase 4 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `vepo_core::stats` reads events for a time window and produces a serializable report: usage, performance (p50, p95 per operation, overhead apart from execution), declaration coverage per language, reliability, storage. The CLI and the MCP tool both render this one model.

**Done when**

1. p50 and p95 match hand-computed values on three fixed datasets (odd, even, and 1 element), using a documented method (nearest rank).
2. A window with fewer than 20 samples for an operation is marked `insufficient_data` and carries the count.
3. Run overhead is computed as total minus execution per event, then aggregated; a fixture where execution dominates proves the two are not conflated.
4. Declaration coverage per language = declaration-level edits / all edits, with languages that only ever fell back shown as 0.0%.
5. With zero events the model is valid, every section says no data, and nothing divides by zero.
6. The model serializes to JSON with a `schema` version field and stable key order.

**Files.**
- May touch: `crates/vepo-core/src/stats.rs`, `crates/vepo-core/src/lib.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/stats.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-13

**Stop if.** Reading 90 days of events takes more than about 200 ms on the 200,000-event fixture.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
