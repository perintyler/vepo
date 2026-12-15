# dog-14: A matrix test covers every publisher and every trigger

Milestone A · plan phase 2.1 · was part of dog-06 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Test-only. The review found four publishers (`run_in_virtual_checkout`; the daemon's `do_checkpoint`; the `vepo open` loop; the mount loop) and more ways to reach them. One table-driven test is the coverage claim; a `grep` for `capture_writes` is not.

**Done when**

1. Rows: ordinary run; leased run (CLI); leased run (MCP); explicit checkpoint; autosave; `slot sync`; lease end; `slot rm`; MCP cached read that checkpoints; open; mount. Columns: under threshold saves; over threshold refuses or holds; override saves once; HEAD moved wins over override; staggered writes trip the window.
2. A source check fails the test if a new call to `put_delta`, `put_delta_and_cas_ref` or `put_delta_and_set_ref` appears outside an allowlist of reviewed call sites (direct edits, compose, rebase, restore are listed with the reason they are not Slot saves).
3. The VM and remote backends are exercised or explicitly listed as limited: their HEAD check sees local staging only (decision 15).
4. The test names its publisher and trigger in each failure message.

**Files.**
- May touch: `crates/vepo-cli/tests/writeback_matrix.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`, `crates/*/src/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/writeback_matrix.rs`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test writeback_matrix`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None in the change; it is the proof of ADR Done-when 3. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-13

**Stop if.** A row fails: stop, report it, and open an item (do not fix it here). Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
