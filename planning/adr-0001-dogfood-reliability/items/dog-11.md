# dog-11: Milestone A is documented: installer, bulk-save guard and recovery

Milestone A · plan phase 1-2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** CHANGELOG, README and a new `docs/DOGFOOD.md` describe the installer, build identity, the guard and its thresholds, the override flags and `vepo recover`. One closing item per milestone keeps `CHANGELOG.md` out of every other footprint.

**Done when**

1. `CHANGELOG.md` has an Unreleased entry for each of dog-01 to dog-10, taken from the `Changelog:` line of its pull request.
2. `docs/DOGFOOD.md` covers install, rollback, the threshold table, both override flags, and each `vepo recover` subcommand with one example.
3. `ARCHITECTURE.md` gains a short section on the save guard and the recovery registry.
4. Every command shown in the docs is run in a test or pasted from a real run at the documented commit.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `ARCHITECTURE.md`, `docs/DOGFOOD.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `crates/**`, `scripts/**`

New files (do not exist on `main` at `b16bc0c`): docs/DOGFOOD.md. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation or tests only).

**Run.** `cargo fmt --all -- --check`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-02, dog-09, dog-10

**Stop if.** A documented command behaves differently from its item's Done-when lines.
