# dog-06: The lease daemon answers with typed replies and says what it is

Milestone A · plan phase 2.1 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The wire protocol gains a `hello` request (protocol version, capabilities, `BuildId`) and typed failures: `refused` (reason enum and counts), `unsupported`, and errors. Today a refusal, an old daemon and a broken socket all look alike to a client (finding 2).

**Done when**

1. `hello` returns protocol version, the capability list (including `bulk_guard` once dog-08 lands) and the daemon's build.
2. A daemon built from `main` at `e0d2e0c` answers `hello` with its existing unknown-op reply; the client maps that to `unsupported`, not to an error.
3. `lease_client` returns one of `Ok`, `Refused{..}`, `Unsupported`, `Transport`, `TimedOut` for every request kind.
4. Old and new request forms both still complete an ordinary checkpoint against the new daemon (pinned fixtures of both byte forms).
5. No reply carries a path or message text in the typed fields.

**Files.**
- May touch: `crates/vepo-cli/src/lease.rs`, `crates/vepo-project/src/lease_client.rs`, `crates/vepo-cli/tests/lease_contract.rs`, `changelog.d/dog-06.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/lease_contract.rs`, `changelog.d/dog-06.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test lease_contract`; `cargo test -p vepo-project lease_client`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary (how a refusal is told apart from a failure). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01

**Stop if.** The old daemon's reply to an unknown op is not distinguishable from a transport error. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-06.md`, in this pull request; the milestone's closing item compiles it.
