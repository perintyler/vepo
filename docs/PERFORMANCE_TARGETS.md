# vepo Priority-Ordered Best-in-Class Targets

This document defines the priority-ordered correctness, UX, performance, scale, disk, and memory targets for `vepo`, anchored to local Apple M4 measurements (`git worktree`, `Worktrunk 0.84`, `Riftri 0.7.1`, `Mergiraf 0.20`, `ripgrep`, `git grep`) and published baselines (`jj`, `Watchman`, `Sapling/EdenFS`, `Zoekt`, `Ataraxy Weave`, `SwarmOps`).

> **Note on historical measurements:** Values listed under `Historical (dbedef2, M4)` were measured on an Apple M4 against commit `dbedef2` using earlier index versions (`VTR3`/`VTR5`/`VSYM1`). Current builds use `VTR7` (trigram/bigram index) and `VSYM2` (symbol/outline index).

Every target is meant to be verified automatically by [`scripts/perf_gate.py`](../scripts/perf_gate.py) and `cargo test --workspace` against a release build (`target/release/vepo`).

> **Status (note added 2026-12-31).** These are targets with historical reference values, not current measurements; for measured comparisons see [BENCHMARKS.md](BENCHMARKS.md#current-verdicts). The gate has not been recorded as passing since revision `468287f` ([RELEASE_EVIDENCE.md](RELEASE_EVIDENCE.md)). Two things are known to stand in its way on current `main`: `lease_exec_nocap_3k_ms` is not met (note under P1), and the queue metrics (`queue_exit_and_bisect_ops`, `queue_bisect_3d_ms`, `queue_4d_1bad_ms`) were defined on `vepo queue --land`, which now exits 6 (`VERIFIED_LAND_UNAVAILABLE`) without running the queue. `scripts/perf_gate.py` now measures the supported sequence through [`scripts/queue_land.py`](../scripts/queue_land.py): `vepo queue --json`, then `vepo compose` of the accepted Deltas, then `vepo land`. `queue_bisect_3d_ms` and `queue_4d_1bad_ms` are the sum of the three commands (three process starts and a separate land), with the queue check alone reported as `queue_bisect_3d_check_ms` and `queue_4d_1bad_check_ms`. They are not comparable with the historical values in the tables, which timed one `queue --land` command, and the targets have not been re-derived for the new sequence.

---

## P0 — Critical UX & Correctness Gates (Hard Blockers)

| Metric / Gate Key | Workload / Scale | Historical (`dbedef2`, M4) | Best-in-Class Anchor | Target (Gate Pass) | Stretch |
|---|---|---:|---|---:|---:|
| `grep_parity_correctness` | Regex (`[abc]at`), >2 MiB files, broad & scoped grep | **PASS** (historical `VTR3`; current `VTR7`) | `git grep` / `rg`: 100% recall | **100% parity** | 100% |
| `slot_lifecycle_safety` | Disjoint concurrent edits on close, `gc --dry-run` on live slot, `feat/test` vs `feat_test`, slot-cwd discovery | **PASS** (`review_07`) | `git worktree` / `jj` workspace durability | **0 lost edits, 0 live-slot GC** | 0 |
| `queue_exit_and_bisect_ops` | `vepo queue` (4 deltas, 1 bad; + all-fail case); defined on `vepo queue --land`, see the status note | Non-zero exit PASS; bisect checks TBD | Optimal binary bisect: ≤ 5 checks; `SwarmOps` | **≤ 5 checks** & non-zero exit on all-fail | ≤ 4 checks |
| `ast_structural_coverage_pct` | Real-world TS/JS/JSON commits (`history_replay` on a 42-package TS monorepo: 114 commits, 1,260 modified supported files) | **28.3%** (356/1,260) | `Mergiraf`: 84.1% real-world; `Weave`: 100% 31-case suite | **≥ 75%** real-world Tier-1 coverage (100% byte-exact) | ≥ 85% |

---

## P1 — Daily Inner Loop & Parallel Swarms

| Metric / Gate Key | Workload / Scale | Historical (`dbedef2`, M4) | Best-in-Class Anchor | Target (Gate Pass) | Stretch |
|---|---|---:|---|---:|---:|
| `cold_slot_wave_4x_ms` | 4-agent concurrent `slot create` cold (up to 2,000 TS files, no dependency fixture) | ~1,046 ms (pre-subtree CoW) | M4 `git wt` plain: **749 ms**; `git wt`+deps: **869–1,958 ms**; `Worktrunk`: **2,320 ms**; `Riftri`: **3,101 ms** | **≤ 750 ms** | ≤ 450 ms |
| `warm_slot_wave_4x_ms` | 4-agent concurrent `slot create` warm (up to 2,000 TS files, no dependency fixture) | **80.5 ms** | M4 `git wt` shared deps: **869 ms** | **≤ 100 ms** | ≤ 60 ms |
| `cold_slot_3k_ms` / `hydrate_3k_ms` | Cold slot build / `vepo hydrate` (3k files) | **181.5 ms** | M4 `git worktree add` (3k): **637 ms**; APFS `clonefile` | **≤ 400 ms** | ≤ 200 ms |
| `warm_slot_3k_ms` | Single unleased warm `vepo run` (3k files) | **53.9 ms** | Pure-Rust snapshot + APFS CoW reuse | **≤ 50 ms** | ≤ 25 ms |
| `rollforward_3k_5f_ms` | Incremental roll-forward (5 changed files @ 3k) | **73.7 ms** | `git read-tree` + parallel writes | **≤ 60 ms** | ≤ 25 ms |
| `status_30d_ms` | `vepo status` with 30 active deltas | *(measure)* | `git status --fsmonitor`: 45–84 ms; `wt list` (11): 475 ms | **≤ 35 ms** | ≤ 15 ms |
| `slot_sync_clean_ms` | `vepo slot sync` (clean slot, 3k files) | **11.3 ms** | Watchman / `git fsmonitor`: < 50 ms | **≤ 15 ms** | ≤ 10 ms |
| `lease_exec_cli_3k_ms` | Leased `vepo run` (CLI, 3k files) | **32.4 ms** | `sandbox-exec true` floor (~15 ms) | **≤ 28 ms** | ≤ 18 ms |
| `lease_exec_nocap_3k_ms` | Leased `vepo run --no-capture` (CLI, 3k files) | **28.6 ms** | `sandbox-exec true` floor (~15 ms) | **≤ 25 ms** | ≤ 15 ms |
| `cli_grep_4k_cold_ms` | CLI `vepo grep` cold (4.1k files, first query + `.tri` build) | ~306 ms | M4 `git grep` cold: **57.6 ms**; `rg` cold: **171–220 ms** | **≤ 150 ms** | ≤ 60 ms |
| `cli_grep_3k_warm_ms` | CLI `vepo grep` warm miss (3k files, broad & scoped) | **9.8 / 10.2 ms** | M4 `git grep` warm: **49.5 ms**; `rg` warm: **53.6 ms**; `Zoekt`: 10–20 ms | **≤ 12 ms** | ≤ 10 ms |
| `trigram_inc_update_5f_ms` | Merkle-incremental `VTR7` trigram update after 5-file commit (3k files; historical `VTR5`) | *(measure)* | O(changed files) incremental shard patch | **≤ 15.0 ms** | ≤ 8.0 ms |
| `cli_grep_2char_3k_ms` | CLI `vepo grep` 2-char literal `"zz"` via `VTR7` 64-bit bigram Bloom pre-filter (3k files; historical `VTR5`) | *(measure)* | M4 `git grep` / `rg`: ~50 ms; `VTR7` bigram Bloom | **≤ 15.0 ms** | ≤ 10.0 ms |
| `queue_4d_1bad_ms` | `vepo queue`, then `vepo compose` + `vepo land` (4 deltas, 1 bad); the historical value timed one `vepo queue --land` | 892.6 ms (3d serial) | Parallel warm slot waves + binary bisection | **≤ 350 ms** | ≤ 180 ms |
| `merge_driver_file_ms` | Standalone `vepo merge-driver` per file | **8.4–10 ms** | M4 `git merge-file`: 7–11 ms; `Mergiraf`: 17–21 ms | **≤ 15 ms** | ≤ 10 ms |
| `spawn_4_agents_ms` | 4 × `vepo new` | **84.3 ms** | `git worktree` ×4 (no deps): 169–749 ms | **≤ 60 ms** | ≤ 30 ms |

> **Known regression, 2026-12-15: `lease_exec_nocap_3k_ms` is not met.** A `--no-capture` run no longer executes in the leased Slot, because a lease saves whatever is in its Slot and could save that run's writes later. It runs in its own Slot, so it now costs what an unleased warm run costs (`warm_slot_3k_ms`). Measured on Linux x86_64 (2-core Xeon 2.10 GHz, ext4, 3k files, median of 20): **4.5 ms** before, **32.9 ms** after; a second pair under more load gave 4.9 ms and 40.6 ms. Not measured on the M4. The **≤ 25 ms** target stands and `scripts/perf_gate.py` reports this metric as failing until it is met. It is expected to be recovered by command-scoped isolation (disposable per-command writes), not by returning to the shared Slot.

---

## P2 — Scale, Disk & Memory Hygiene

| Metric / Gate Key | Workload / Scale | Historical (`dbedef2`, M4) | Best-in-Class Anchor | Target (Gate Pass) | Stretch |
|---|---|---:|---|---:|---:|
| `rollforward_3k_all_ms` | Incremental roll-forward (all 3k files changed) | **989.8 ms** | `git reset --hard` (3k): ~2,300 ms | **≤ 350 ms** | ≤ 200 ms |
| `large_write_10mb_text_ms` | Large-artifact write latency: `vepo edit` / capture of 10 MB JSON file (median) | *(measure)* | Fast-path Tier-3 CAS + zstd level 1 | **≤ 35 ms** | ≤ 20 ms |
| `large_write_50mb_bin_ms` | Large-artifact write latency: `vepo edit` / capture of 50 MB incompressible binary (median) | *(measure)* | Entropy-gated uncompressed CAS write | **≤ 45 ms** | ≤ 25 ms |
| `disk_100d_500e_mb` | `.vepo/` disk after 100 deltas / 500 edits | **1.07 MB** | Git packed objects (~0.5–1.5 MB) | **≤ 4.0 MB** | ≤ 1.5 MB |
| `cas_compression_ratio_text` | Raw text bytes / on-disk `.vepo/objects/` bytes for compressible JSON/source blobs | *(measure)* | Git loose zlib (~3–4×) / zstd | **≥ 3.0×** | ≥ 4.5× |
| `gc_reclaim_unreferenced_pct` | Create 20 MB of blobs in a delta, drop delta ref, run `vepo gc`, % unreferenced bytes reclaimed | *(measure)* | `git gc --prune=now`: 100% | **≥ 95%** | 100% |
| `index_size_monorepo_mb` | `.tri` index size on 4.1k files | **25.4 MB** | `Zoekt` compressed shards | **≤ 10.0 MB** | ≤ 5.0 MB |
| `rss_grep_3k_mb` | Peak RSS on warm `vepo grep` (3k files) | **8.25 MB** | `ripgrep`: 10–50 MB RSS | **≤ 20.0 MB** | ≤ 12.0 MB |

---

## P3 — Micro-Latency Guardrails (Non-Flaky Ceilings)

| Metric / Gate Key | Workload / Scale | Historical (`dbedef2`, M4) | Best-in-Class Anchor | Target (Gate Pass) | Stretch |
|---|---|---:|---|---:|---:|
| `cli_edit_ts_ms` | CLI `vepo edit` (Tier-1 TS) | **17.5 ms** | macOS spawn floor (~7–9 ms) + Tree-sitter | **≤ 15.0 ms** | ≤ 10.0 ms |
| `mcp_read_ms` | Persistent MCP `vepo_read` | **0.05 ms** | In-process cached view | **≤ 0.50 ms** | ≤ 0.20 ms |
| `mcp_edit_ms` | Persistent MCP `vepo_edit` (Tier-1 TS) | **0.76 ms** | Cached Tree-sitter + 1 SQLite tx | **≤ 1.00 ms** | ≤ 0.60 ms |
| `mcp_grep_ms` | Persistent MCP `vepo_grep` (3k warm `.tri`, current `VTR7`; historical `VTR5`) | **0.50 ms** | Cached `VTR7` trigram intersection | **≤ 0.80 ms** | ≤ 0.30 ms |
| `mcp_grep_2char_ms` | Persistent MCP `vepo_grep` 2-char literal `"zz"` (3k warm `VTR7` bigram Bloom; historical `VTR5`) | *(measure)* | Cached `VTR7` 64-bit bigram Bloom pre-filter | **≤ 1.50 ms** | ≤ 0.60 ms |
| `sym_lookup_mcp_ms` | Persistent MCP `vepo_find_symbol` (`query: "fn_0_0"`, 3k files, `VSYM2`) | *(measure)* | In-memory O(1) repo-wide symbol index (`VSYM2`) | **≤ 0.20 ms** | ≤ 0.10 ms |
| `read_symbol_mcp_ms` | Persistent MCP `vepo_read` (`symbol: "fn_0_0"`, 3k files, `VSYM2`) | *(measure)* | Direct symbol byte-range slice (`VSYM2`) | **≤ 0.25 ms** | ≤ 0.12 ms |
| `read_lines_large_mcp_ms` | Persistent MCP `vepo_read` (`start_line: 8000, end_line: 8050`, 10k-line file) | *(measure)* | O(1) line-offset index range slice | **≤ 0.20 ms** | ≤ 0.10 ms |
| `mcp_compose_ms` | Persistent MCP `vepo_compose` | **0.14 ms** | Sub-ms algebraic compose | **≤ 0.50 ms** | ≤ 0.20 ms |

---

## Running the Gate

```bash
python3 scripts/perf_gate.py
python3 scripts/perf_gate.py --save-baseline .notes/perf/baseline.json   # record a baseline
python3 scripts/perf_gate.py --baseline .notes/perf/baseline.json        # compare against it
```

All measurements use median-of-N timings on isolated temporary repositories (`VEPO_SKELETON_DIR`, `VEPO_DEP_CACHE_DIR`, `VEPO_INDEX_DIR` scoped to temp dirs).
