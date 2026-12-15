# dog-11: Leased runs from the CLI and from MCP go through the daemon's guard, and `capture: false` publishes nothing

Milestone A · plan phase 2.1 · was part of dog-04 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `try_run_in_lease` (CLI) and `try_mcp_run_in_lease` (MCP) run in the live Slot and then send a checkpoint, so they never reach dog-10's code. Both are what daily clients use. MCP also sends a checkpoint when `capture` is false (finding 1).

**Done when**

1. The harness's rewrite through `vepo run` **with an active lease** is refused with the same text as without one.
2. The same through MCP `vepo_run` with a lease returns a tool error carrying signal and counts; `allow_bulk_save: true` saves once.
3. `vepo run --allow-bulk-save` with a lease passes the override for the held version only.
4. MCP `vepo_run` with `capture: false` and a lease leaves the Delta id unchanged even when the command wrote files (today it can publish).
5. A refused leased run leaves the files in the Slot and says so; nothing suggests re-running the command.
6. Each of: lease present or absent × CLI or MCP × capture on or off × under or over threshold × HEAD moved or not, has a row in the test table.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/bulk_save_leased_run.rs`, `changelog.d/dog-11.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/bulk_save_leased_run.rs`, `changelog.d/dog-11.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_leased_run`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test agent_contract`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-10

**Stop if.** An existing client depends on `capture: false` still checkpointing. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-11.md`, in this pull request; the milestone's closing item compiles it.
