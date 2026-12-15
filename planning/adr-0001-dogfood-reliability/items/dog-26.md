# dog-26: MCP tools `vepo_note`, `vepo_notes` and `vepo_stats`

Milestone C · plan phase 5.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Agents can report friction and read statistics without leaving the MCP session.

**Done when**

1. `tools/list` includes the three tools with input schemas.
2. `vepo_note {text}` stores a note marked `source: mcp` and returns its id.
3. `vepo_notes {since?}` returns the same JSON as `vepo notes --json`.
4. `vepo_stats {since?, section?}` returns the same JSON as `vepo stats --json` for the same window.
5. The existing MCP tool-count and schema tests are updated, not loosened.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-25, dog-18, dog-23

**Stop if.** `vepo-mcp` would need to depend on `vepo-cli` to build the report (the model must come from `vepo-core`).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
