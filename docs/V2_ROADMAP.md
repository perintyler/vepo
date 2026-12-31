# vepo v2 Roadmap & Targets

> **Status (note added 2026-12-31): historical.** This is the roadmap as written before `v0.1.0` (12 December 2026). Batches A–C record what was completed then and are not maintained; the table at the end lists targets, not measurements. Two statements no longer describe the binary:
>
> - **Queue landing.** `vepo queue --land` is unavailable: it exits 6 (`VERIFIED_LAND_UNAVAILABLE`) and publishes nothing, because a queue check cannot establish which source tree it exercised. `vepo queue` still composes, tests and reports which combinations pass; landing is a separate `vepo land`.
> - **`vepo land` behind `HEAD`.** `vepo land` refuses a Delta whose base is behind `HEAD` and asks for `vepo rebase <name> --onto HEAD`; it does not rebase automatically.
>
> For what each command does today see `vepo <command> --help` and the status columns of [INTERFACE_SPEC.md](INTERFACE_SPEC.md); for measurements see [BENCHMARKS.md](BENCHMARKS.md).

This document captures vepo's strategic priorities, large-monorepo performance targets, and "just works" workflow-integration roadmap.

## Core Moat & Strategic Focus

vepo's compounding advantage is unifying **Edit-Time Semantic Deltas + Instant Warm Shared-Dep Slots + Test-Verified Speculative Merge Queue (`Base ⊕ Δ_1 ⊕ … ⊕ Δ_n` → verify → bisect → land)**, while remaining invisible to existing coding agents, IDEs, and Git workflows.

Explicit non-goals for v2:
- Turning `VSYM2` into a full compiler/LSP replacement (keep it focused on fast declaration jump and symbol-range slicing).
- Promoting `mac-fskit` to `--backend auto` before `mac-skeleton` is bulletproof on 25–100 GB dirty monorepos and FSKit meets metadata throughput & sandbox parity targets.
- Hardcoding per-repo directory exceptions in Rust instead of declarative `vepo.toml` rules.

---

## Batch A — Large-Repo Silent-Cliff Fixes

- [x] **Raise Tier-1 size ceiling for structured lockfiles/configs** (`crates/vepo-lift/src/lib.rs`): allow `yaml_lift` and `json_lift` up to 32 MiB (keeping 1 MiB for tree-sitter CST lifting) so real 2–15 MiB `pnpm-lock.yaml` and `package-lock.json` files commute at Tier-1 instead of silently falling back to Tier-3 `PutBlob`.
- [x] **Parallelize `grep_with_options` unindexed fallback** (`crates/vepo-direct/src/lib.rs`): replace the single-threaded fallback loop with Rayon parallel verification + `blob_oid` resolution for cold or `QueryPlan::All` queries.
- [x] **Add `monorepo-real` profile to `scripts/perf_gate.py`**: measure dirty-host cold slots, 5 MiB `pnpm-lock.yaml` 2-level compose, physical APFS block delta (`du -sk`), and `rg` shim fast-path hit rate.

## Batch B — "Just Works" Workflow Integration

- [x] **Zero-env slot auto-discovery (`.vepo-slot-meta`)**: write `.vepo-slot-meta` (`delta`, `sock_path`, `slot_dir`, `repo_root`) inside each leased slot; auto-discover it in `rg_shim` and `vepo-mcp` so `rg` acceleration and active-Delta MCP defaults work automatically in Claude Code, Cursor, Zed, Codex App, and subshells without `eval "$(vepo slot env)"`.
- [x] **Lazy read-only `vepo mcp` + unified `delta` defaults + `vepo_verify` config**: never create `.vepo/` on MCP startup in non-opted-in repos; default `delta` on all single-delta write/inspect MCP tools; add `force` to `vepo_delta_create` schema; load `vepo.toml` in `vepo_verify`; expose `merge_parent` and `push` in `vepo_export`.
- [x] **`vepo doctor` + complete `vepo status`**: add `vepo doctor [--json]` (checks `$PATH` shim precedence, repo opt-in, IDE configs, orphan daemons, index warmth, CoW/FSKit readiness); display active slots and pinned mounts in `vepo status`; emit a 1-line dim TTY hint when Codex shim bypasses an uninitialized repo.
- [x] **Zero-corruption GUI config patching & stable binary path**: prefer stable symlink paths (`~/.local/bin/vepo`, `/opt/homebrew/bin/vepo`) in `resolve_vepo_bin()`; make `setup_zed` and `setup_vscode` JSONC-safe (fail-closed, never `unwrap_or_default()` on write); fix duplicate `[setup]` in `setup_codex_app`; use `# BEGIN/END vepo` markers in `.git/hooks/post-checkout`; register MCP in `setup_claude`.

## Batch C — Multi-Agent Orchestrator & Human Ergonomics

- [x] **Orchestrator-grade `vepo queue`**: add `--auto-rebase`, `--regen-lockfiles`, `cfg.env` forwarding into `verify_opts`, and structured failure diagnostics (`exit_code`, `stdout`/`stderr` tails) in `--json` output.
- [x] **Rich `vepo slot create --json`**: include the complete `env` map (`VEPO_DELTA`, `VEPO_BASE_OID`, `VEPO_SLOT`, `VEPO_SLOT_DIR`, `VEPO_LEASE_SOCK`, `VEPO_PORT_OFFSET`, `CARGO_TARGET_DIR`, `GOCACHE`, port overrides, `services`) so orchestrators need only one subprocess call.
- [x] **Smart `vepo land` & `vepo -C ... try` fix**: allow `vepo land` when host dirty files are disjoint from Delta touched paths and auto-rebase cleanly when behind `HEAD`; match `Cmd::Try` directly instead of `args().nth(1)`.
- [x] **First-class `vepo mount`**: unhide `vepo mount`, support full `MountOpts` (`env`, `sync_files`, `services`), CAS retry on save, base-diff sync on rebase, and in-place Delta switching.

---

## v2 Performance & Quality Targets (25–100 GB Monorepos, 4–10 Agents)

| Priority | Metric | Target Budget |
| --- | --- | --- |
| P0 | `dirty_host_cold_slot_16k_ms` | `<= 1,500 ms` (16k tracked + 50k `node_modules` + 200 dirty/ignored) |
| P0 | `physical_apfs_disk_delta_4x_mb` | `<= 50 MB` physical blocks for 4 warm slots |
| P0 | `lockfile_2level_lift_10mb` | 100% Tier-1 clean compose on 5–10 MiB `pnpm-lock.yaml` in `<= 400 ms` |
| P0 | `grep_unindexed_fallback_16k_ms` | `<= 300 ms` (parallelized, within 2x of `rg`) |
| P0 | `polyglot_ast_coverage_pct` | `>= 80%` Tier-1 across TS/JS/Vue/Ruby/Python/Rust/Go/YAML/JSON (100% byte-exact) |
| P1 | `slot_wave_8x_warm_16k_ms` | `<= 250 ms` warm 8x wave / `<= 3,000 ms` cold 8x wave |
| P1 | `vtr7_cold_build_50k_ms` & `rss_mb` | `<= 3,500 ms`; `<= 512 MB` peak RSS @ 50k files |
| P1 | `vtr7_vsym2_disk_ratio_50k` | `VTR7 <= 0.35x` text size; `VSYM2 <= 25 MB` @ 50k |
| P1 | `vsym2_cold_and_inc_50k_ms` | Cold `<= 4,000 ms`; 10-file incremental `<= 50 ms`; warm RSS `<= 64 MB` |
| P1 | `rg_shim_fastpath_hit_rate_pct` | `>= 90%` hit rate on recorded agent `rg` corpus; fallback overhead `<= 3 ms` |
| P1 | `dep_diverge_cow_sync_ms` | `<= 2,500 ms` to seed writable CoW `node_modules` (50k files) |
| P2 | `fskit_stat_readdir_ops_sec` | `stat >= 25,000 ops/s`; `readdir` (1k) `<= 5 ms`; mount/unmount `<= 500 ms` |
| P2 | `concurrent_mcp_8x_p99_ms` | 0 `SQLITE_BUSY`; `vepo_edit` p99 `<= 15 ms`; `vepo_read` p99 `<= 2 ms` |
