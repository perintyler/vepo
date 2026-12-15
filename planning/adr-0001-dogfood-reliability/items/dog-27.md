# dog-27: After a switch, the installer reports processes and integrations still on another build

Milestone A · plan phase 1 · was part of dog-02 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Stale daemons are how yesterday's binary saves today's rewrite (pre-mortem 1). The installer lists them; it stops nothing.

**Done when**

1. It asks each lease socket it can find for `hello` and each reply's build; daemons on another build, and daemons that answer `unsupported` (pre-guard), are listed with `vepo lease end <name>` for each.
2. `vepo setup --check-paths` (new) reports agent integrations whose config pins a versioned executable path instead of `~/.local/bin/vepo`; the installer runs it and prints the result.
3. MCP servers cannot be probed from outside: the installer says so and prints how to check (`serverInfo` build in the client's log).
4. It exits 0 with the list; `--strict` exits non-zero if any stale daemon exists.

**Files.**
- May touch: `scripts/dogfood-install.sh`, `crates/vepo-cli/src/setup.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/dogfood_install_inventory.rs`, `changelog.d/dog-27.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install_inventory.rs`, `changelog.d/dog-27.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 190, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test dogfood_install_inventory`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Install path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-26, dog-24

**Stop if.** Lease sockets cannot be enumerated without knowing every repository (then list only those under paths given by `--repos`). Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-27.md`, in this pull request; the milestone's closing item compiles it.
