# dog-16: Slot events say cold or warm, reused or rebuilt, and why

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The Slot projectors report whether a mount was cold or warm, whether a Slot was reused, and the rebuild reason from a closed enum; `vepo run` and the lease daemon include it in their events.

**Done when**

1. A first run in a new repo records `slot: cold`; the next records `warm, reused`.
2. Changing the lockfile between runs records a rebuild with reason `lockfile_changed`; a base change records `base_changed`.
3. The backend (`mac-skeleton`, `linux-overlay`, …) is on every run and lease event.
4. Reasons are an enum; an unknown cause records `other`, never free text.

**Files.**
- May touch: `crates/vepo-project/src/mac_skeleton.rs`, `crates/vepo-project/src/linux_overlay.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/tests/events_slot.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-cli/tests/events_slot.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_slot`; `cargo test -p vepo-project`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-15

**Stop if.** The rebuild reason is decided in more than these two projectors (FSKit, VM, remote): record `other` there and list them, do not widen silently.

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.
