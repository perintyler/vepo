# dog-53: MCP tools `vepo_note`, `vepo_notes` and `vepo_stats`, scoped to the session's repository

Milestone C · plan phase 5.1 · was part of dog-26 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Agents report friction and read statistics. An MCP session so far could only see its own repository; these tools must not quietly widen that (review, R2).

**Done when**

1. `tools/list` returns exactly 24 tools: the 21 existing names unchanged plus these three; `cli_mcp_stdio_roundtrip` in `e2e.rs` asserts the exact set.
2. `vepo_note {text}` stores a note with source `mcp` for the session's repository.
3. `vepo_notes {since?, resolved?}` and `vepo_stats {since?, section?}` return only the session repository's notes and events, and equal `vepo notes --json` and `vepo stats --json` run in that repository with the same clock.
4. There is no argument that returns other repositories' data (decision 13); a test with two repositories proves it.
5. `vepo_notes` can resolve a note (`resolve: <id>`) only if it belongs to the session's repository.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/e2e.rs`, `crates/vepo-cli/tests/mcp_user_tools.rs`, `changelog.d/dog-53.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/mcp_user_tools.rs`, `changelog.d/dog-53.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test e2e cli_mcp_stdio_roundtrip`; `cargo test -p vepo-cli --test mcp_user_tools`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Gives an agent endpoint access to user-level data. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-52, dog-39

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-53.md`, in this pull request; the milestone's closing item compiles it.
