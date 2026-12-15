# dog-23: `vepo stats --storage` reports what GC would actually reclaim

Milestone B · plan phase 4 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The storage section uses the same reachability code as `vepo gc --dry-run`, so the reclaimable figure equals what a real `gc` then frees.

**Done when**

1. In a fixture repo, `vepo stats --storage --json` reclaimable bytes equals the bytes `vepo gc --dry-run --json` reports, and equals the store's size drop after a real `vepo gc`.
2. The estimate takes no GC lock that blocks writers and deletes nothing (a test hashes `.vepo/` before and after).
3. Pending recoveries are shown with count and bytes and are never counted as reclaimable.
4. Outside a repository, `--storage` reports only the user-level directories (versions, events, recovery).

**Files.**
- May touch: `crates/vepo-cli/src/stats.rs`, `crates/vepo-core/src/store.rs`, `crates/vepo-cli/tests/stats_storage.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/stats.rs, crates/vepo-cli/tests/stats_storage.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test stats_storage`; `cargo test -p vepo-core store`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Touches the store's GC code (read-only use). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-22

**Stop if.** The dry-run logic lives inline in `main.rs` and must move before it can be shared (then this item also touches `main.rs`; it already depends on its last toucher).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
