# dog-02: scripts/dogfood-install.sh installs a chosen revision side by side and switches to it atomically

Milestone A · plan phase 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The installer builds a named Git revision outside the working tree, installs it to `~/.local/share/vepo/versions/<sha>/`, smoke-tests it, then switches `~/.local/bin/vepo` in one rename. `cargo build --release` in the development checkout can then never change the daily binary.

**Done when**

1. `dogfood-install.sh <rev>` builds from a clean export of `<rev>` (never the working tree) and installs `versions/<full sha>/bin/vepo`, read-only.
2. The switch happens only after the build and the smoke tests (`vepo --version` reports that sha and `clean`; `vepo init` + `new` + `edit` + `read` in a temp repo) pass; a failed build or smoke test leaves `~/.local/bin/vepo` pointing where it did.
3. `~/.local/bin/vepo` is a symlink replaced by `rename(2)` of a temporary symlink; a reader never sees it missing.
4. `--rollback` switches to the previously active version without compiling; `--list` prints installed versions, marking current and previous.
5. A revision that does not contain commit `0ed7a5e` (the merged HEAD-movement fix) is refused.
6. An existing non-symlink `~/.local/bin/vepo` is moved aside to `vepo.pre-dogfood` once, with a printed notice, never deleted.
7. After a switch the script lists running `vepo` lease daemons and MCP servers that still run another version, with the command to restart each; it stops none of them.
8. Every path is under `VEPO_DOGFOOD_PREFIX` when that is set, so the test never touches the real home.

**Files.**
- May touch: `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): scripts/dogfood-install.sh, crates/vepo-cli/tests/dogfood_install.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test dogfood_install` (uses `VEPO_DOGFOOD_PREFIX` and a stub build command). Mac run, by the owner on his Mac after merge: `./scripts/dogfood-install.sh main && vepo --version`.

**Risk.** Upgrade and rollback path of the daily installation. Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01

**Stop if.** The owner's current `vepo` is installed somewhere other than `~/.local/bin` (see owner decision 2). A running lease daemon breaks when its binary's directory stays in place but the symlink moves.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
