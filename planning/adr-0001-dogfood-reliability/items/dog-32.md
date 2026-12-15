# dog-32: Milestone C is documented: notes, MCP tools, automatic GC and the weekly review

Milestone C · plan phase 5-6 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** CHANGELOG, `docs/DOGFOOD.md` and the agent guides describe notes, the three MCP tools, automatic GC and its switches, and the weekly loop.

**Done when**

1. `CHANGELOG.md` has an entry for each of dog-25 to dog-31.
2. `docs/CLAUDE_CODE.md` and `docs/CODEX.md` show `vepo_note` being used to report friction.
3. `docs/DOGFOOD.md` documents `auto_gc` as off by default, its thresholds, and what it never removes.
4. The ADR's Done-when lines (adr-spec.md section 9) are each ticked with the test or run that proves them, or marked NOT PROVEN.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `docs/DOGFOOD.md`, `docs/CLAUDE_CODE.md`, `docs/CODEX.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `crates/**`, `scripts/**`

New files (do not exist on `main` at `b16bc0c`): docs/DOGFOOD.md. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation or tests only).

**Run.** `cargo fmt --all -- --check`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-24, dog-26, dog-29, dog-30, dog-31

**Stop if.** An ADR Done-when line has no proving test.
