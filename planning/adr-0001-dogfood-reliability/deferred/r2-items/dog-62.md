# dog-62: Milestone C is documented, and the weekly loop is rehearsed once with the owner

Milestone C · plan phase 5-6 · was part of dog-32 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Docs and changelog for notes, MCP tools and automatic GC, and one real pass through all nine steps.

**Done when**

1. `CHANGELOG.md` contains every fragment `dog-51` to `dog-61`.
2. `docs/CLAUDE_CODE.md` and `docs/CODEX.md` show `vepo_note`; `docs/DOGFOOD.md` documents `auto_gc`: off by default, the two thresholds and their defaults, the interval, the undo window, what it never removes.
3. Rehearsal, recorded in the pull request body: a week's report was produced; the owner accepted one recommendation; a regression test or benchmark scenario was written for it; the fix was installed with the installer; the following week's `--compare` is linked.
4. The pull request body lists ADR Done-when 1 to 13, each with the test or run that proves it. Any line without proof keeps this item open.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `docs/DOGFOOD.md`, `docs/CLAUDE_CODE.md`, `docs/CODEX.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `crates/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `docs/DOGFOOD.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation only).

**Run.** `cargo fmt --all -- --check`. Mac run: the rehearsal is on the owner's machine.

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-50, dog-53, dog-58, dog-59, dog-61

**Stop if.** The rehearsal needs a second week of data: the item stays open; it is not closed on a simulated week. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
