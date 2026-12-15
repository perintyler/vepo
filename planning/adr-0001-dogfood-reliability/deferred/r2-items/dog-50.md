# dog-50: Milestone B is documented and its changelog compiled

Milestone B · plan phase 3-4 · was part of dog-24 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** What is recorded, the privacy rules, the off switch, and `vepo stats`.

**Done when**

1. `CHANGELOG.md` contains every fragment `dog-29` to `dog-49`.
2. `docs/DOGFOOD.md` states: local only; what is never recorded; how to turn it off and what happens to a broken config; where files are; retention; and links `docs/EVENT_SCHEMA.md`.
3. `docs/PERFORMANCE_TARGETS.md` has the per-command overhead from dog-41 with runner and date.
4. It states that the `rg` shim's separate opt-in argument log is not part of events and is not affected by `VEPO_EVENTS`.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `ARCHITECTURE.md`, `docs/DOGFOOD.md`, `docs/PERFORMANCE_TARGETS.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `crates/**`, `scripts/**`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `docs/DOGFOOD.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation only).

**Run.** `cargo fmt --all -- --check`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-28, dog-41, dog-49

**Stop if.** A documented field is not in `docs/EVENT_SCHEMA.md`. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).
