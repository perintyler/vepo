# dog-08: `vepo recover` lists, shows and discards recoveries, and every refusal registers one

Milestone A · plan phase 2.2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The three places that call `preserve_slot` register a record, and `vepo recover`, `recover show <id>` and `recover discard <id>` read the registry (legacy directories included).

**Done when**

1. A `vepo open` that ends with HEAD moved creates a record; `vepo recover` lists its id, Delta, reason and age.
2. A stopped `vepo mount` with held edits creates a record; the `.recovery` message names the id.
3. `vepo recover show <id>` prints the record and the worktree path; `--json` on both commands.
4. `vepo recover discard <id>` asks for confirmation at a terminal, requires `--yes` otherwise, removes the worktree and then the record; it refuses an id it does not know.
5. A legacy `.recovery-*` directory appears in `vepo recover` without any migration step.
6. `vepo recover` with nothing pending prints one line and exits 0.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-project/src/slot_head.rs`, `crates/vepo-cli/tests/recover_cli.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/src/recover.rs, crates/vepo-cli/tests/recover_cli.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_cli`; `cargo test -p vepo-project slot_head`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Deletes data (`recover discard`). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-06, dog-07

**Stop if.** `preserve_slot` cannot learn the Delta name or reason without a signature change that ripples past the listed files.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
