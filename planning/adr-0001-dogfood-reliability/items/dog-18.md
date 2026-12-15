# dog-18: The MCP server records one event per tool call

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Each `tools/call` records the tool name (closed set), outcome, error category and duration.

**Done when**

1. A `vepo_edit` call records one `mcp_tool` event with tool `vepo_edit` and outcome `ok`.
2. A failing call records the error category, not the message; a test passes a path and a pattern containing a marker string and asserts the marker is absent from the event files.
3. An unknown tool name records tool `unknown`.
4. With events off, the MCP test suite passes unchanged.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-14, dog-05

**Stop if.** `vepo-mcp` cannot reach the build identity, which lives in `vepo-cli` (then the caller passes it in; say which signature changes).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
