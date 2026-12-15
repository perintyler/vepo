# dog-04: `vepo run` and MCP `vepo_run` refuse or confirm a bulk save

Milestone A · plan phase 2.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `run_in_virtual_checkout` evaluates the guard after capture and before anything is written to the Delta. At a terminal it asks; unattended it refuses, says what happened to the files, and names `--allow-bulk-save`. This is the path the 3,449-file incident took.

**Done when**

1. Regression: a `vepo run` whose command rewrites 3,449 tracked files, with no terminal, exits non-zero, leaves the Delta's id unchanged, and prints the tripped signal and `--allow-bulk-save`.
2. The same command with `--allow-bulk-save` saves all files.
3. With a terminal on stdin and stderr, the user is asked once; `y` saves, anything else refuses.
4. A refused unattended run says that the command's file changes were not saved and went with the Slot (as the HEAD refusal does today), and that running it again with the flag saves them. This is owner decision 5, option (a).
5. `--allow-bulk-save` does not bypass the HEAD guard: with HEAD moved and the flag set, the save is still refused with the HEAD message.
6. MCP `vepo_run` takes `allow_bulk_save` (default false) and returns the refusal as a tool error with the same text.
7. A run under every threshold behaves exactly as before (existing `e2e` and `agent_contract` suites unchanged and green).

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/confirm.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/bulk_save_run.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/confirm.rs, crates/vepo-cli/tests/bulk_save_run.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_run`; `cargo test -p vepo-cli --test e2e`; `cargo test -p vepo-mcp`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Safety boundary; data-loss path. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01, dog-03

**Stop if.** The owner answers decision 5 with (b), preserve: then this item also depends on dog-07 and must be rewritten before it starts. The guard cannot run before the publication lock is taken.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
