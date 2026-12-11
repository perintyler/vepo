# vepo Best-in-Class Performance Targets

This document defines the measurable performance, scale, disk, and memory targets for `vepo`. Every target is verified automatically by [`scripts/perf_gate.py`](../scripts/perf_gate.py) against a release build (`target/release/vepo`) with zero functional regressions across `cargo test --workspace`.

## Target Matrix

| Metric Key (`scripts/perf_gate.py`) | Scale / Workload | Baseline (pre-opt) | Target (Gate Pass) | Stretch | Reference |
|---|---|---:|---:|---:|---|
| `mcp_read_ms` | Persistent MCP `vepo_read` | 0.56 ms | **≤ 0.3 ms** | ≤ 0.2 ms | In-process `gix` blob read |
| `mcp_edit_ms` | Persistent MCP `vepo_edit` (Tier-1 TS) | 1.69 ms | **≤ 0.8 ms** | ≤ 0.6 ms | Cached Tree-sitter + 1 SQLite tx |
| `mcp_grep_ms` | Persistent MCP `vepo_grep` (3k warm `.tri`) | 2.77 ms | **≤ 0.5 ms** | ≤ 0.3 ms | `mmap` trigram intersection |
| `mcp_compose_ms` | Persistent MCP `vepo_compose` | 0.20 ms | **≤ 0.5 ms** | ≤ 0.2 ms | Sub-ms algebraic compose |
| `cli_edit_ts_ms` | CLI `vepo edit` (Tier-1 TS) | 14.7 ms | **≤ 12.0 ms** | ≤ 10.0 ms | OS spawn (~7–8 ms) + ~2–4 ms work |
| `cli_grep_3k_warm_ms` | CLI `vepo grep` (3k warm `.tri` miss) | 13.1 ms | **≤ 12.0 ms** | ≤ 10.0 ms | `mmap` `.tri` before tree walk |
| `cli_grep_3k_scoped_ms` | CLI `vepo grep` (3k path-filtered miss) | 16.2 ms | **≤ 12.0 ms** | ≤ 10.0 ms | `.tri` used for path-filtered grep |
| `spawn_4_agents_ms` | 4 × `vepo new` | 59.8 ms | **≤ 60.0 ms** | ≤ 30.0 ms | `git worktree` ×4: 169 ms (no deps) |
| `cold_slot_3k_ms` | Cold slot build (3k tracked files) | 545.9 ms | **≤ 400.0 ms** | ≤ 200.0 ms | `git worktree add` (3k): 637 ms |
| `warm_slot_3k_ms` | Unleased warm `vepo run` (3k files) | 93.2 ms | **≤ 45.0 ms** | ≤ 25.0 ms | Pure-Rust `.git` + parallel snapshot |
| `rollforward_3k_5f_ms` | Incremental roll-forward (5 files @ 3k) | 241.6 ms | **≤ 60.0 ms** | ≤ 25.0 ms | `git read-tree` + parallel writes |
| `rollforward_3k_all_ms` | Incremental roll-forward (3k changed files) | 2,302 ms | **≤ 350.0 ms** | ≤ 200.0 ms | **7–10× speedup** vs `git reset` |
| `lease_exec_cli_3k_ms` | Leased `vepo run` (CLI, 3k files) | 74.9 ms | **≤ 28.0 ms** | ≤ 18.0 ms | `sandbox-exec true` floor (~15 ms) |
| `lease_exec_nocap_3k_ms` | Leased `vepo run --no-capture` (CLI, 3k) | 76.4 ms | **≤ 25.0 ms** | ≤ 15.0 ms | Zero checkpoint sleep on `--no-capture` |
| `slot_sync_clean_ms` | `vepo slot sync` (clean slot) | 37.5 ms | **≤ 15.0 ms** | ≤ 10.0 ms | Combined IPC + zero hardcoded sleep |
| `queue_bisect_3d_ms` | `vepo queue --land` (3 deltas, 1 bad) | 591.8 ms | **≤ 350.0 ms** | ≤ 180.0 ms | Fast warm mounts + parallel waves |
| `disk_100d_500e_mb` | `.vepo/` disk after 100 deltas / 500 edits | *(measure)* | **≤ 4.0 MB** | ≤ 1.5 MB | Incremental checkpoints + compact CAS |
| `rss_grep_3k_mb` | Peak RSS on warm `vepo grep` | *(measure)* | **≤ 35.0 MB** | ≤ 20.0 MB | `memmap2` `.tri` |

## Running the Gate

```bash
# Quick gate (3k files, ~20–30s)
python3 scripts/perf_gate.py

# Compare against saved baseline
python3 scripts/perf_gate.py --baseline .notes/perf/latest.json
```

All measurements use median-of-N timings on isolated temporary repositories (`VEPO_SKELETON_DIR`, `VEPO_DEP_CACHE_DIR`, `VEPO_INDEX_DIR` scoped to temp dirs).
