# dog-15: The MCP server records one event per request and one per run it executes

Producers · r2 dog-39 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The wrapper sits at the JSON-RPC entry, before dispatch, so malformed and unknown requests are counted.

**Done when**

1. `tools/call` for a known tool: one `mcp_tool` with the `Tool` value, outcome, `ErrorCategory`, duration.
2. An unknown tool name: `Tool::unknown`. A request that is not valid JSON-RPC or lacks a tool name: `Tool::malformed`. The name the client sent is never stored.
3. `vepo_run` without a lease: one `mcp_tool`, one `run`, one `save` (if capturing and something changed), all from the server. With a lease: one `mcp_tool` and one `run` from the server, one `save` from the daemon, linked by `parent_op`.
4. The server's build is the build of the `vepo` binary that started it; `vepo mcp` calls `build::set` before serving, and `initialize` returns it in `serverInfo`.
5. Privacy probe through a real `vepo mcp` process: markers in the tool name, a path argument, a grep pattern, file contents, the JSON-RPC id and the command's stdout; none appears in the events (raw, hex, base64).
6. Recording off: the same calls create no file. Recording on: the expected count per call, from a table in the test.
7. MCP reads that checkpoint a lease first do not record a `run`; the daemon's `save` stands alone.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_mcp.rs`, `changelog.d/dog-15.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/tests/events_mcp.rs`, `changelog.d/dog-15.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 280, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test events_mcp`; `cargo test -p vepo-cli --test e2e cli_mcp_stdio_roundtrip`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-14

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-15.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
