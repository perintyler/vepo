# dog-05: Lease checkpoint and lease end refuse a bulk save unless told otherwise

Milestone A · plan phase 2.1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The lease daemon evaluates the guard in `do_checkpoint`; `vepo lease checkpoint <name> --allow-bulk-save` and the checkpoint request carry the override. The files stay in the Slot when a save is refused.

**Done when**

1. A checkpoint of a Slot with 100 newly changed files fails with the tripped signal; the Delta id is unchanged; the files are still in the Slot.
2. `vepo lease checkpoint <name> --allow-bulk-save` then saves them, once; the next checkpoint is guarded again.
3. `vepo lease end` with a refused capture does not remove the Slot.
4. A checkpoint triggered implicitly (by `vepo read`, MCP reads, `vepo slot sync`) reports the refusal and does not pass an override.
5. The override does not bypass the HEAD guard.
6. An old client talking to a new daemon, and a new client to an old daemon, still complete an ordinary checkpoint (the request field is optional).

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-project/src/lease_client.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/bulk_save_lease.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/bulk_save_lease.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_lease`; `cargo test -p vepo-cli --test lifecycle_chaos`; `cargo test -p vepo-project lease_client`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Safety boundary; data-loss path. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-04

**Stop if.** The lazy-Slot path (`lazy_slot.rs`) saves without passing through `do_checkpoint`.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
