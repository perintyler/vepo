# dog-27: An agent can write a note through MCP, and can read nothing

Notes · r2 dog-53 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** One write-only tool, `vepo_note`. There is no MCP tool to list notes or read statistics in this ADR (owner decision 6): an agent session cannot see another project's notes because it cannot see any.

**Done when**

1. `tools/list` returns exactly 22 tools: the 21 existing names and `vepo_note`. `cli_mcp_stdio_roundtrip` in `e2e.rs` asserts the exact set of names (today it asserts only the count) and the input schema of `vepo_note`.
2. `vepo_note {text}` stores a note with source `mcp` for the session's repository and returns only its id.
3. The tool's result never includes other notes, counts of notes, or any event data.
4. `Tool::vepo_note` was reserved in dog-03; this item uses it and the `mcp_tool` event for a note call carries no text (probe with a marker).
5. `docs/CLAUDE_CODE.md` and `docs/CODEX.md` gain three lines each on when an agent should call it.

**Files.**
- May touch: `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/e2e.rs`, `crates/vepo-cli/tests/mcp_note.rs`, `docs/CLAUDE_CODE.md`, `docs/CODEX.md`, `changelog.d/dog-27.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/tests/mcp_note.rs`, `changelog.d/dog-27.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 130, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test e2e cli_mcp_stdio_roundtrip`; `cargo test -p vepo-cli --test mcp_note`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Gives an agent endpoint a write into user-level data. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-26

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-27.md`, in this pull request (tests-only items too: one line saying what was measured or proven).
