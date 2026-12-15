# dog-07: Clients never retry a refused save, and will not save through a daemon that cannot guard

Milestone A · plan phase 2.1 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** CLI and MCP use the typed replies. The compatibility fallbacks that today retry any failed request stop retrying a refusal. A daemon without the `bulk_guard` capability is told apart and handled by owner decision 10.

**Done when**

1. `cmd_lease_checkpoint`, `vepo slot sync`, `vepo slot rm` and `end_lease_resp` do not fall back or retry when the reply is `Refused`; they still fall back on `Unsupported`.
2. The orphan-retirement path in `lease.rs` no longer follows a failed capturing `end` with a non-capturing one when the failure was a refusal: the lease and its files stay.
3. MCP's leased run reports a refusal with its reason and counts instead of `lease checkpoint failed`.
4. Against a daemon without `bulk_guard`, a client that is about to save prints that the lease predates the guard and must be restarted (`vepo lease end` then start); it does not save through it (decision 10, option a).
5. MCP `initialize` reports the server's `BuildId` in `serverInfo`.
6. `vepo read` remains read-only: no checkpoint is added to it (decision 12).

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/lease.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/lease_clients.rs`, `changelog.d/dog-07.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/lease_clients.rs`, `changelog.d/dog-07.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test lease_clients`; `cargo test -p vepo-mcp`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-06, dog-03

**Stop if.** Refusing to save through an old daemon breaks `agent_contract` in a way that cannot be fixed by restarting the lease in the test. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-07.md`, in this pull request; the milestone's closing item compiles it.
