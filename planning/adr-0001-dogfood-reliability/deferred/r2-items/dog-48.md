# dog-48: Two builds are compared like for like

Milestone B · plan phase 4 · was part of dog-22 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The comparison arithmetic and the rule for which builds are compared.

**Done when**

1. Samples are grouped by operation, backend, Slot state (cold or warm) and the workload-size bucket from the event; only groups present in both builds are compared.
2. Under 20 samples on either side: `insufficient` with both counts, no percentage.
3. `current` is the build of the running binary; `previous` is the most recent other clean build with events in the window; dirty and unknown builds are never chosen automatically and can be named explicitly.
4. The same events and clock give byte-identical JSON; ties order by operation name.
5. An unknown sha is an error listing the builds that have events (shas only).

**Files.**
- May touch: `crates/vepo-core/src/stats_compare.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-48.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/stats_compare.rs`, `changelog.d/dog-48.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_compare`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-46

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-48.md`, in this pull request; the milestone's closing item compiles it.
