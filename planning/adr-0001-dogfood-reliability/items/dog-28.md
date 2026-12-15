# dog-28: An automatic-GC policy decides when and how much to clean, and is off by default

Milestone C · plan phase 5.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A pure policy: given disk thresholds, store and cache sizes, the time of the last cleanup and a rate limit, return run or skip with a byte budget. No caller yet.

**Done when**

1. With `auto_gc = "off"` (the default) the policy always returns skip.
2. With it on, a store over `auto_gc_max_store_gb` or free disk under `auto_gc_min_free_gb` returns run; otherwise skip.
3. It returns skip if a cleanup ran within `auto_gc_min_interval` (default 6h), whatever the sizes.
4. The decision carries a reason enum for the event.
5. Thresholds of 0 or negative are rejected.

**Files.**
- May touch: `crates/vepo-core/src/auto_gc.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-core/src/user_config.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/auto_gc.rs, crates/vepo-core/src/user_config.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core auto_gc`; `cargo test -p vepo-core user_config`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Policy for data-deleting code. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Yes: `auto_gc` defaults to off; a test asserts the default (RULES R6).

**Depends on.** dog-25, dog-27

**Stop if.** Free-disk measurement is not portable between macOS and Linux with `libc` alone.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
