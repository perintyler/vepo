# dog-10: An ordinary `vepo run` refuses or confirms a bulk save

Milestone A · plan phase 2.1 · was part of dog-04 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `run_in_virtual_checkout` evaluates the guard after capture and before the publication lock. At a terminal it asks. Unattended it refuses and names `--allow-bulk-save`. This covers only the non-leased path; dog-11 covers the other.

**Done when**

1. The harness's 3,449-file rewrite through `vepo run` with no lease and no terminal exits non-zero, leaves the Delta id unchanged, and prints signal, counts and the flag.
2. With `--allow-bulk-save` it saves; a following run that changes 3 files saves without the flag.
3. With a terminal on stdin and stderr the user is asked once, outside the publication lock; `y` saves.
4. On `n` at a terminal the checkout is handed to the recovery path of dog-18 once that exists; until then the message says the changes were not saved and were discarded with the Slot. It never says that running the command again is equivalent (decision 5).
5. Unattended refusal: the message says the changes were not saved and went with the Slot.
6. `--allow-bulk-save` with HEAD moved is still refused with the HEAD message.
7. `--no-capture` lifts nothing and trips nothing; `agent_contract` and `e2e` pass unchanged.

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/confirm.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-cli/tests/bulk_save_run.rs`, `changelog.d/dog-10.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/confirm.rs`, `crates/vepo-cli/tests/bulk_save_run.rs`, `changelog.d/dog-10.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_run`; `cargo test -p vepo-cli --test e2e`; `cargo test -p vepo-cli --test agent_contract`; `cargo test -p vepo-mcp`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-09, dog-05, dog-02

**Stop if.** The guard cannot run before `acquire_pub_lock` without restructuring the lift loop beyond this item's files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-10.md`, in this pull request; the milestone's closing item compiles it.
