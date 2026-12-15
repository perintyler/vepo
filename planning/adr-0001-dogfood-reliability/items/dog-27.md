# dog-27: Destructive-operation regression tests exist before any automatic cleanup

Milestone C · plan phase 5.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A test-only item: one suite that proves `vepo gc` in every mode cannot remove reachable data, active Slots, or pending recoveries. Automatic GC may not ship before this is green (plan, 5.2).

**Done when**

1. For each of `gc`, `gc --all`, `gc --prune-landed`: every named Delta reads back byte-identical afterwards.
2. A Delta being written by a concurrent `vepo run` during `gc` survives (publication lock).
3. A Slot held by a live lease, and its files, survive `gc --all`.
4. A pending recovery and the registry survive every mode.
5. Each test fails when its protection is removed: the pull request lists, per test, the one-line mutation that was tried and the failure it produced.

**Files.**
- May touch: `crates/vepo-cli/tests/gc_destructive.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/gc_destructive.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation or tests only).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test gc_destructive`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None in the change itself (tests only); it is the gate for dog-28 and dog-29.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-10

**Stop if.** A test exposes a real defect in `gc`: stop, report it, and open its own item (do not fix it here).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
