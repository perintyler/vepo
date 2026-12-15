# dog-56: The automatic-GC policy decides run or skip, and is off unless turned on

Milestone C · plan phase 5.2 · was part of dog-28 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A pure decision. No byte budget: the sweeper cannot honour one, so the promise is dropped (finding 8).

**Done when**

1. Precedence: `VEPO_AUTO_GC=off`, then config `auto_gc` (default `off`), then thresholds. Off always skips.
2. Run when store bytes ≥ `auto_gc_max_store_gb` or free disk ≤ `auto_gc_min_free_gb` (defaults 20 and 10; both in GiB; equality runs).
3. Skip when the last cleanup started less than `auto_gc_min_interval` ago (default 6h), whatever the sizes; a missing measurement skips.
4. A config with an invalid threshold skips and warns once; it never runs on defaults.
5. The decision carries a reason enum.

**Files.**
- May touch: `crates/vepo-core/src/auto_gc.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-core/src/user_config.rs`, `changelog.d/dog-56.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/auto_gc.rs`, `crates/vepo-core/src/user_config.rs`, `changelog.d/dog-56.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 170, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core auto_gc`. Mac run, before merge, on a Mac with a scratch `HOME`: `cargo test -p vepo-core auto_gc` (free-space measurement).

**Risk.** Policy for deleting without a command. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Yes: default off, asserted by a test (RULES R6).

**Depends on.** dog-51, dog-55

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-56.md`, in this pull request; the milestone's closing item compiles it.
