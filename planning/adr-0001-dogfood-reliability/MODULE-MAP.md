# Module map: ADR 0001 (dogfooding and reliability)

Read-only pass over `main` at `b16bc0c`. Every path below was checked with `git cat-file -e origin/main:<path>`. Line numbers are at that commit and will drift.

## 1. Key files and entry points

| Subsystem | Files | What is there |
| --- | --- | --- |
| CLI | `crates/vepo-cli/src/main.rs` (5,934 lines) | Every subcommand is a variant of `enum Cmd` (from line 167) and an arm of one `match` in `main()` (line 1187). `#[command(version)]` at line 19 prints only `CARGO_PKG_VERSION`. Submodules: `lease.rs`, `mount.rs`, `rg_shim.rs`, `setup.rs`. |
| Run write-back | `crates/vepo-project/src/lib.rs` | `run_in_virtual_checkout`: mount, exec, then capture and lift (from about line 495). Returns `RunOutcome` (line 195: `cold_ms`, `mount_ms`, lifted and ignored files). Called by the CLI and by MCP (`crates/vepo-mcp/src/lib.rs:1187`, `:1436`). |
| Lease write-back | `crates/vepo-cli/src/lease.rs` | Daemon loop: `do_sync` (line 469) and `do_checkpoint` (line 546). `cmd_lease_checkpoint` (1336), `end_lease_resp` (1393). Client side: `crates/vepo-project/src/lease_client.rs` (`checkpoint_active_lease`, line 85; wire form `{"op":"checkpoint","capture":true}`). |
| `vepo open` write-back | `crates/vepo-cli/src/main.rs` about 2835 to 2900 | Poll loop; on exit with HEAD moved calls `preserve_slot` (line 2870). |
| Live mount write-back | `crates/vepo-cli/src/mount.rs` | Watch loop with `CaptureStamp::begin` (line 196); holds edits while HEAD is away; on error calls `preserve_slot` (line 518) and writes `.vepo/mounts/<name>.recovery`. |
| HEAD guard | `crates/vepo-project/src/slot_head.rs` | `check_slot_head`, `check_checkout_head`, `CaptureStamp`, `HeadMoved`, `preserve_slot` (line 283: moves the checkout to `<pool>/.recovery-XXXX/worktree`). Merged in `0ed7a5e`. |
| Capture | `Projector::capture_writes` in `crates/vepo-project/src/lib.rs:218` | Implemented per backend: `mac_skeleton.rs`, `linux_overlay.rs`, `mac_fskit.rs`, `mac_vm.rs`, `remote_overlay.rs`, `plugin.rs`. Returns `RawWriteSet` (line 188). |
| Store and GC | `crates/vepo-core/src/store.rs`, `cas.rs` | SQLite (`rusqlite`, bundled) at `.vepo/vepo.db`; CAS at `.vepo/objects`. `gc_prune_unreferenced(dry_run)` (store.rs:1447), `sweep_unreferenced` (cas.rs:274), `acquire_gc_lock`, `acquire_pub_lock`. `vepo gc` arm at `main.rs:1850`. |
| Slot pool | `crates/vepo-project/src/mac_skeleton.rs` | Pool under `$VEPO_SKELETON_DIR`, else `~/.vepo`, else `~/.cache/vepo/skeletons` (`main.rs:1955`). Size sweep from line 653 removes non-Slot directories of a repository pool. |
| Config | `crates/vepo-core/src/config.rs` | `VepoConfig::load(repo_root)` reads the repository's `vepo.toml`. There is no user-level config file today. |
| MCP | `crates/vepo-mcp/src/lib.rs` (2,603 lines) | Tool list from line 198 (21 tools, `vepo_delta_create` to `vepo_rewind`); dispatch `match` from line 523. |
| Lifting | `crates/vepo-lift/src/lib.rs` and one file per language | `ts_lift.rs`, `vue_lift.rs`, `json_lift.rs`, `yaml_lift.rs`, `toml_lift.rs`, `hunk_lift.rs` (line fallback). Edits carry an `OpTier`. |
| Scripts | `scripts/` | `perf_gate.py` (targets in `docs/PERFORMANCE_TARGETS.md`), `dogfood_suite.py`, `reliability_harness.py`, `bench.py`. None is run by CI. |
| CI | `.github/workflows/ci.yml` | `cargo fmt --check`, `cargo clippy -D warnings`, `cargo test --workspace` on `ubuntu-latest` and `macos-latest`; a Linux runtime-isolation job. Runs on every pull request, this planning one included. |

## 2. Boundaries and invariants

- **Four write-back paths, five call sites.** `vepo run` (and MCP `vepo_run`), lease checkpoint, lease end, `vepo open`, `vepo mount`. Each already brackets capture with the HEAD guard. A guard added to one and not the others is the failure this ADR exists to prevent.
- **Lift happens under the publication lock.** `acquire_pub_lock` is held from `lift_file` to `put_delta_and_set_ref` so GC cannot sweep new blobs. Anything that refuses a save must decide before taking it or release it cleanly.
- **`preserve_slot` renames, it does not copy.** The preserved tree sits beside the pool, outside the sweeper's repo-marker scope. Nothing records that it exists.
- **A refused `vepo run` discards.** Its error text says "The command's file changes were discarded" (`vepo-project/src/lib.rs:501`). Only interactive paths preserve.
- **Per-repo state is `.vepo/`; per-user state today is only the Slot pool.** `~/.local/share/vepo/` does not exist yet.
- **Crate direction.** `vepo-core` ← `vepo-lift` ← `vepo-direct` ← `vepo-git`, `vepo-project` ← `vepo-mcp` ← `vepo-cli`. Anything MCP must use cannot live in `vepo-cli`.
- **`main.rs` is the bottleneck.** Any item that adds a subcommand or flag touches it, so those items are serialized. New logic goes in new files; `main.rs` gets only the variant and the dispatch line.

## 3. Test commands

| What | Command |
| --- | --- |
| Static | `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings` |
| Everything | `cargo test --workspace` (needs `rg` on `PATH`) |
| One crate's unit tests | `cargo test -p vepo-core <filter>`; `-p vepo-project`; `-p vepo-mcp` |
| One CLI integration suite | `cargo test -p vepo-cli --test <e2e\|agent_contract\|lifecycle_chaos\|chaos_simulator\|qa_pipelines\|real_dev_simulation\|rg_shim_parity\|webapp_serve>` |
| Performance targets | `cargo build --release && python3 scripts/perf_gate.py` (local, not CI) |

New integration tests go in new files under `crates/vepo-cli/tests/`, one per item, so items do not collide on `e2e.rs` (4,578 lines).

## 4. Risk paths

`vepo` has no gate and none of the protocol labels, so these are applied by the orchestrator when it writes each pull request (ork `orchestrate` skill, Mode B). The mapping of ork RULES R2a to this repository:

| Trigger | Paths or reason in `vepo` | Consequence |
| --- | --- | --- |
| Safety boundary | The save guard and its four callers: `crates/vepo-project/src/save_guard.rs`, `slot_head.rs`, the write-back sites in section 1 | Two reviews |
| Deletes data | `vepo gc`, the pool sweeper, `recover discard`, event retention, automatic GC: `crates/vepo-core/src/store.rs`, `cas.rs`, `crates/vepo-project/src/mac_skeleton.rs`, new `auto_gc.rs` | Two reviews |
| Upgrade and rollback | `scripts/dogfood-install.sh` | Two reviews; proven by the owner on his Mac |
| Privacy boundary | New `crates/vepo-core/src/events.rs` (what is written to disk) | Two reviews |
| Trust root | `.github/**` | No item touches it. If one must, it stops (owner hold, R2b) |
| Full-run trigger | `Cargo.lock`, `Cargo.toml` | No item adds a dependency. If one must, it stops and the item is widened |
| Mac proof | Slot projection differs by OS (`mac_skeleton.rs` and `linux_overlay.rs`) | The hosted `macos-latest` job runs the same suites; only the installer needs the owner's Mac |
| Off by default (R6) | Automatic GC | Ships dormant; turning it on by default is an owner decision |
