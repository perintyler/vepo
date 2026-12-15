# dog-43: The report model is defined once, with every section's fields, in `vepo-core`

Milestone B · plan phase 4 · was part of dog-20 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The CLI, the MCP tool, the weekly script and the workload generator all consume this JSON. Its fields are fixed here, including ones filled by later items.

**Done when**

1. Sections and fields: usage (commands, active days, builds seen); performance (per operation: p50, p95, samples, warm and cold projection separately, checkpoint, run overhead, change against previous build); coverage (per language: declaration, line, blob counts and percent); reliability (failed operations by category, refused saves by reason, unexpected bulk changes, pending recoveries); storage (filled by dog-46; `last_auto_gc` filled by dog-58); opportunities (filled by dog-49).
2. Sample-size suppression is separate from the arithmetic: under 20 samples a figure is present with `insufficient: true` and its count.
3. Coverage percent is declaration / (declaration + line); a language with zero edits is absent, one with only fallbacks is 0.0.
4. Zero events: a valid model, every section empty, no division by zero.
5. JSON has a `schema` number, keys in declaration order, and is byte-identical for the same events and clock.
6. Workload characteristics for dog-60 (bucketed file counts, change sizes, language and operation mix) are a section of the model.

**Files.**
- May touch: `crates/vepo-core/src/stats_report.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-43.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/stats_report.rs`, `changelog.d/dog-43.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 270, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_report`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-42

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-43.md`, in this pull request; the milestone's closing item compiles it.
