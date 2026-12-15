# dog-09: `vepo recover diff` and `recover restore --into` bring refused work back as a new Delta

Milestone A · plan phase 2.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `recover diff <id>` shows the preserved files against the record's base commit. `recover restore <id> --into <name>` lifts them into a new Delta at that base. Restoring never writes to the original Delta.

**Done when**

1. `recover diff <id>` output equals `git diff --no-index` of base tree against the worktree for tracked and new files, artifacts excluded.
2. `recover restore <id> --into recovered-feature` creates Delta `recovered-feature` at the record's base; `vepo diff recovered-feature` equals `recover diff <id>`.
3. `--into` naming an existing Delta is refused, with no flag to force it.
4. Without `--into` the name defaults to `recovered-<original>`, suffixed `-2`, `-3` if taken.
5. Restore leaves the record and worktree in place; only `discard` removes them.
6. Restore is itself subject to the HEAD guard's base (it lifts against the recorded base, not the worktree's current HEAD) and is exempt from the bulk-save prompt, since the user asked for exactly this.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/tests/recover_restore.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/recover.rs, crates/vepo-cli/tests/recover_restore.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_restore`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Restore path. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-08

**Stop if.** Lifting a worktree needs a helper that today lives inline in `main.rs` (then the footprint must widen and serialize after dog-10).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
