# dog-33: Every CLI invocation records one `command` event, however it exits

Milestone B · plan phase 3 · was part of dog-14 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The build identity is set at start, and one event is written at every exit: normal return, error, and the direct `process::exit` calls in `main.rs`.

**Done when**

1. `vepo new x` records one `command` event: command `new`, outcome `ok`, duration, backend when one was used.
2. The command field comes from the `Cmd` variant through an exhaustive `match` to a closed enum; `vepo run x -- echo MARKER` and `vepo edit x path/MARKER.ts ..` leave no `MARKER` in any file under the data directory, decoded or raw.
3. Errors map to a closed category enum by type (`head_moved`, `bulk_save_refused`, `conflict`, `not_found`, `usage`, `io`, `other`); a test table gives one command per category.
4. A command that ends through `process::exit` (a failing leased run, `vepo run` with a non-zero child) records its event first; a clap usage error records `usage`.
5. `--version`, `help-all`, `stats`, `notes`, `gc --dry-run`, `mcp` (it records per tool) and the `rg` shim record no `command` event; a neighbouring `vepo new` in the same test does.
6. With the data directory unwritable, `agent_contract` passes.

**Files.**
- May touch: `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_cli.rs`, `changelog.d/dog-33.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_cli.rs`, `changelog.d/dog-33.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_cli`; `cargo test -p vepo-cli --test agent_contract`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds payloads from arguments). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-32, dog-27

**Stop if.** Typed error categories need marker types threaded through more than `main.rs`. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-33.md`, in this pull request; the milestone's closing item compiles it.
