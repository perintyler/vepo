# dog-28: Milestone A is documented and its changelog compiled

Milestone A · plan phase 1-2 · was part of dog-11 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Each item ships a fragment in `changelog.d/`. This item compiles them into `CHANGELOG.md` and writes the user docs for the installer, the guard and recovery (decision 1).

**Done when**

1. `CHANGELOG.md` Unreleased contains the text of every `changelog.d/dog-01.md` to `dog-27.md` that exists.
2. `docs/DOGFOOD.md` covers: install, rollback, stale daemons; the three thresholds and the window; `--allow-bulk-save` on `run`, `lease checkpoint` and `mount`; the disposition table (what is preserved, held, discarded); each `vepo recover` subcommand.
3. Each documented command line appears in a test named in the pull request body, with the test's name beside it.
4. `ARCHITECTURE.md` gains a section naming the four publishers and where the guard sits.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `ARCHITECTURE.md`, `docs/DOGFOOD.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `crates/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `docs/DOGFOOD.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation only).

**Run.** `cargo fmt --all -- --check`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-14, dog-27

**Stop if.** A documented behaviour has no test. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
