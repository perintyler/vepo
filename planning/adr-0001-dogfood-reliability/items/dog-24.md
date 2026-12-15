# dog-24: Milestone B is documented: what is recorded, privacy, and `vepo stats`

Milestone B · plan phase 3-4 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** CHANGELOG, `docs/DOGFOOD.md`, ARCHITECTURE and the performance targets describe the event store, every field recorded, the privacy rules, the off switch, and `vepo stats`.

**Done when**

1. `docs/DOGFOOD.md` lists every event kind and field, generated from or checked against the schema by a test.
2. It states: local only, no network; no source, contents, file names, paths, raw arguments or raw error text; how to turn recording off; where the files are; the retention.
3. `docs/PERFORMANCE_TARGETS.md` gains the measured instrumentation overhead.
4. `CHANGELOG.md` has an entry for each of dog-12 to dog-23.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `ARCHITECTURE.md`, `docs/DOGFOOD.md`, `docs/PERFORMANCE_TARGETS.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `crates/**`, `scripts/**`

New files (do not exist on `main` at `b16bc0c`): docs/DOGFOOD.md. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation or tests only).

**Run.** `cargo fmt --all -- --check`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-11, dog-16, dog-17, dog-18, dog-23

**Stop if.** The schema test and the document disagree.
