# dog-07: A persistent recovery registry records every preserved checkout

Milestone A · plan phase 2.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A registry under `~/.local/share/vepo/recovery/` holds one record per refused interactive save: id, original Delta name and id, base commit, refusal reason, time, and the path of the preserved worktree. Today the only trace is a path in an error message.

**Done when**

1. `data_dir()` returns `$VEPO_DATA_DIR`, else `$XDG_DATA_HOME/vepo`, else `~/.local/share/vepo`, and creates it with mode 0700.
2. `Registry::record(..)` writes one record atomically (temp file + rename) and returns a short id; two processes recording at once both succeed with different ids.
3. `list`, `get(id)` and `remove(id)` work across process restarts.
4. A record whose worktree path no longer exists is listed as `missing`, not dropped.
5. `discover_legacy(pool_dirs)` finds `.recovery-*/worktree` directories made by the HEAD-movement fix that have no record and returns them as records with reason `legacy`.
6. Nothing in this module deletes a worktree.

**Files.**
- May touch: `crates/vepo-core/src/data_dir.rs`, `crates/vepo-core/src/recovery.rs`, `crates/vepo-core/src/lib.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/data_dir.rs, crates/vepo-core/src/recovery.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core recovery`; `cargo test -p vepo-core data_dir`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** Records need more than the fields above to restore a Delta (for example the Delta's ops at refusal time).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
