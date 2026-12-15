# dog-39: The MCP server records one event per request, including malformed ones

Milestone B · plan phase 3 · was part of dog-18 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The wrapper sits at the JSON-RPC entry, before dispatch.

**Done when**

1. `tools/call` for a known tool records `mcp_tool` with the tool from a closed enum, outcome, category, duration.
2. An unknown tool name records `unknown`, never the name the client sent; a malformed request records `malformed`.
3. Markers in the tool name, a path argument, a pattern, the JSON-RPC id and the command's stdout are absent from the decoded events and raw files.
4. A leased `vepo_run` produces exactly one `mcp_tool` (from the server) and one `run` (from the daemon, `parent_op` linking them); an unleased one produces one of each from the server.
5. The server sets its `BuildId` from the binary that started it (`vepo mcp` passes it in).
6. Recording off: the same calls write nothing; recording on: they write the expected count.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_mcp.rs`, `changelog.d/dog-39.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/events_mcp.rs`, `changelog.d/dog-39.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test events_mcp`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-37, dog-36

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-39.md`, in this pull request; the milestone's closing item compiles it.
