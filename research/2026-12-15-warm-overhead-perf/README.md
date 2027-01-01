# Warm Execution Overhead: Baseline & Bottleneck Breakdown

**Date:** 2026-12-15  
**Base revision:** `4bf4914` (`origin/main`) + `feat/run-lifecycle-trace` (`VEPO_SLOT_TRACE=1` phase timers, `OnceLock`-gated)  
**Harness:** [bench_warm_overhead.py](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/bench_warm_overhead.py)  
**Raw data:**
- macOS (`ripgrep`, `vue` no deps, `linux`): [mac_baseline.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/mac_baseline.json)
- macOS (`vue_with_deps`, 15,530 files in `node_modules`): [mac_vue_deps_baseline.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/mac_vue_deps_baseline.json)
- Linux (`ripgrep`, `vue` with `node_modules`, `linux`): [linux_baseline.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/linux_baseline.json)
- GCP lifecycle & cleanup log: [cloud.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/cloud.json)

---

## 1. Environments

| Platform | Hardware / VM | OS / FS | Load during bench |
|---|---|---|---|
| **macOS (APFS)** | Rented Mac mini M6 (`rmac`, ARM64, 10 cores) | macOS 27.0, APFS | 2.65–3.20 (quiet) |
| **Linux (ext4)** | GCP `vepo-warm-perf` (`e2-standard-8`, 8 vCPUs, 32 GB RAM, 60 GB `pd-ssd`, deleted after 9.3 min) | Debian 12, Linux 6.1.0-57-cloud-amd64, ext4 + unprivileged `overlayfs` | 2.22–2.95 (quiet) |

Every benchmark ran a release build (`cargo build --release --bin vepo`) with `VEPO_NO_SHIM=1`, `VEPO_LAZY_SLOT=0`, `VEPO_SLOT_TRACE=1`, `n=7` sequential samples per mode (`n=12` for 4x concurrent), executing `true` so wall time measures pure Vepo execution overhead. Zero failures (`fail=0`) across all runs.

---

## 2. Baseline Summary (Wall p50 / p95 in ms)

### macOS / APFS (`MacWarmSkeletonProjector`)

| Repo | Cold Warmup | Warm Capture-ON | Warm `--no-capture` | Warm Cross-Delta | Warm Leased | 4x Concurrent (`--no-capture`) | Git Retained Worktree (`git status && true`) | State Disk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **ripgrep** (small) | 86.9 | **24.2** / 24.6 | **23.9** / 24.2 | **33.6** / 34.2 | **31.3** / 32.7 | **33.3** / 45.3 | 15.3 / 15.7 | 16.3 MB |
| **vue** (no deps) | 159.3 | **31.6** / 32.3 | **31.4** / 31.7 | **42.4** / 45.0 | **30.9** / 32.1 | **41.9** / 56.2 | 25.0 / 25.7 | 35.5 MB |
| **vue_with_deps** (15.5k `node_modules` files) | 388.1 | **168.9** / 198.0 | **176.0** / 184.9 | **200.1** / 205.9 | **25.4** / 31.9 | **209.6** / 230.5 | 15.7 / 38.1 | 36.6 MB |
| **linux** (97,376 files) | 16,689.5 | **476.4** / 489.4 | **477.8** / 482.0 | **531.4** / 536.3 | **41.4** / 55.1 | **2,634.3** / 2,644.1 | 172.7 / 286.6 | 7,327.9 MB |

*Resource usage (p50):* `linux` warm one-shot burns **2,120–2,188 ms CPU** (5,653 ms under 4x concurrency) and **54.3 MB peak RSS**; `warm_leased` uses **8.6 ms CPU** and **9.4 MB peak RSS**.

### Linux / ext4 (`LinuxOverlayProjector`)

| Repo | Cold Warmup | Warm Capture-ON | Warm `--no-capture` | Warm Cross-Delta | Warm Leased | 4x Concurrent (`--no-capture`) | Git Retained Worktree (`git status && true`) | State Disk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **ripgrep** (small) | 7,414.7 | **42.1** / 91.2 | **42.4** / 43.0 | **43.6** / 80.6 | **6.8** / 8.0 | **76.3** / 89.4 | 17.7 / 18.1 | 5.0 MB |
| **vue** (with `node_modules`) | 1,454.3 | **47.4** / 49.5 | **46.8** / 49.8 | **46.5** / 49.2 | **7.2** / 7.3 | **78.9** / 87.9 | 32.5 / 33.0 | 374.2 MB |
| **linux** (97,398 files) | 23,647.4 | **1,866.8** / 1,880.8 | **1,866.6** / 1,878.8 | **1,858.4** / 1,877.9 | **7.0** / 10.1 | **5,281.6** / 5,319.4 | 227.6 / 240.2 | 1,858.0 MB |

*Resource usage (p50):* `linux` warm one-shot burns **1,104 ms CPU** and **30.4 MB peak RSS**; `warm_leased` uses **5.3 ms CPU** and **15.1 MB peak RSS** (**267x faster** than unleased).

---

## 3. Root-Cause Bottleneck Breakdown

Every major millisecond of warm overhead is now attributed to exact code paths:

### Bottleneck A — `--no-capture` runs the full pre-snapshot + post-snapshot + classifier walk (macOS & Linux)
- **Measured cost:**
  - macOS `linux` `--no-capture`: `mount_pre_snapshot` (**98.5 ms**) + `run_capture_writes` (**209.7 ms**) + `run_lift_commit` (**86.8 ms**) = **395.0 ms (82.7% of total 477.8 ms)**!
  - macOS `linux` **4x concurrent `--no-capture`**: **2,293.9 ms (87.1% of total 2,634.3 ms)** — 4 processes simultaneously doing 2× 97k-file parallel walks, thrashing `kern.maxvnodes`.
  - Linux `linux` `--no-capture`: `run_lift_commit` (**129.2 ms**).
- **Root cause:** `crates/vepo-project/src/lib.rs:615-617` sets `preserve_artifacts = opts.keep_artifacts || (!capture_to_delta && ref_to_update.is_some())`, so **every** `--no-capture` run on a named Delta still executes `mount_pre_snapshot` (full 97k-file tree walk), `capture_writes()` (second full 97k-file tree walk + `SplitPlaneClassifier::for_repo`), `SplitPlaneClassifier::for_repo` AGAIN in `lib.rs:648`, and `store.acquire_pub_lock()`!
- **Even for capture-ON:** `lib.rs:648` constructs `SplitPlaneClassifier::for_repo(repo_root)` (a single-threaded `WalkDir(max_depth=6)` across all 97k files) **before** checking `if raw_writes.writes.is_empty()` — costing **86.3 ms on macOS** and **129.1 ms on Linux** on every single no-op run!

### Bottleneck B — `has_tracked_under()` spawns N sequential `git ls-tree` subprocesses in monorepos (macOS `vue_with_deps`)
- **Measured cost:** `mount_sync_deps` = **130.1–149.8 ms** (**77% of total 168.9 ms**) on `vue_with_deps` (15.5k `node_modules` files across ~25 workspace packages), vs **6.2 ms** without `node_modules`.
- **Root cause:** `crates/vepo-project/src/mac_skeleton.rs:426-439` (`has_tracked_under`) runs `git -C <repo> ls-tree --name-only <base_oid> -- <rel>` as a fresh subprocess for **every** `packages/*/node_modules` directory on **every** warm mount (~26 subprocesses × ~5 ms = 130 ms).

### Bottleneck C — Linux overlayfs runs `git add --intent-to-add` inside the overlay on every warm run (Linux `linux`)
- **Measured cost:** `run_exec_total` = **1,434.7 ms** (**76.9% of total 1,866.8 ms**) on `linux` kernel, blowing up to **4,754.5 ms** under 4x concurrency!
- **Root cause:** `crates/vepo-project/src/linux_overlay.rs:495-507` runs `git add --intent-to-add -- <new_delta_files>` inside the mounted overlayfs on every invocation. That forces overlayfs to **copy-up the 12 MB `.git/index`** into `upper/` and rewrite all 97,398 index entries — and then `unmount()` spends another **55.5 ms** deleting it.

### Bottleneck D — Redundant host/slot walks on every warm mount (macOS & Linux)
- **macOS `linux`:**
  - `mount_host_dist_walk` = **25.3 ms** (`mac_skeleton.rs:2395`, walking host repo depth-3 looking for `dist/` on every run).
  - `mount_sync_deps` = **24.9 ms** (walking host repo depth-3 looking for `node_modules` even on a C/Rust repo with no JS manifests).
  - `mount_intent_to_add` = **52.0 ms** on `warm_cross_delta` (`git add -N` subprocess).
  - `unmount_index_check` = **9.4 ms** (reading `.git/index` on every unmount).
- **Linux `linux`:**
  - `run_mount_total` = **236.8 ms**: `populate_base_lower` (`linux_overlay.rs:63,132`) spawns TWO full-repo Git subprocesses (`git diff -z --name-only <base_oid>` + `git ls-files --others --exclude-standard -z`) on every run.

### Bottleneck E — Leased execution is already fast (7 ms Linux / 25–41 ms macOS), and zero telemetry runs used it
- `warm_leased` achieves **6.8–7.2 ms** across all repos on Linux (**267x faster** than unleased on `linux`) and **25.4–41.4 ms** on macOS (**11.5x faster** on `linux`, **6.6x faster** on `vue_with_deps`), using <10 ms CPU and <15 MB RSS.

---

## 4. Ranked Optimization Proposals

| Rank | Optimization | Target Bottleneck | Expected Impact | Correctness / Risk Notes |
|---:|---|---|---|---|
| **1** | **Lazy `SplitPlaneClassifier` + fast-path `--no-capture` (skip pre/post full-tree snapshots when `!capture_to_delta && !keep_artifacts`)** | Bottleneck A (`lib.rs:615,648`, `mac_skeleton.rs:2766`) | **macOS `linux` `--no-capture`:** `478 ms -> ~75 ms` (**6.4x**); **4x concurrent:** `2,634 ms -> ~150 ms` (**17x**); **capture-ON:** `-86 ms` macOS / `-129 ms` Linux. | Must ensure `--no-capture` never saves writes, never contaminates an active lease, and `--keep-artifacts` still explicitly preserves `dist/`/`*.tsbuildinfo`. Unmount must still revert any test writes cleanly (or use a disposable verification slot). |
| **2** | **Replace `has_tracked_under()` `git ls-tree` subprocesses with in-process `gix` tree lookup (cached per `base_oid`)** | Bottleneck B (`mac_skeleton.rs:426-439`) | **macOS `vue_with_deps`:** `169 ms -> ~45 ms` (**3.8x**); scales linearly with monorepo package count (100+ packages save >500 ms). | Pure read-only equivalence: `gix` checks exact same `base_oid` tree. Fall back to `git ls-tree` only if `gix` fails. |
| **3** | **Avoid overlayfs `.git/index` copy-up on Linux (`linux_overlay.rs:495-507`)** | Bottleneck C (`linux_overlay.rs:495-507`) | **Linux `linux` one-shot:** `1,867 ms -> ~300 ms` (**6.2x**); **4x concurrent:** `5,282 ms -> ~500 ms` (**10x**). | Only needed for `git diff` inside the overlay to see newly-added Delta files. Either patch a lightweight cached/pre-built index in `base_lower/.git/index` keyed by `(base_oid, intent_added_paths)` or skip `git add -N` when not needed / do in-process index append with `gix-index`. |
| **4** | **Fast-path unchanged warm Slots & eliminate redundant host walks (`mount_host_dist_walk`, `mount_sync_deps`, `populate_base_lower`)** | Bottleneck D (`mac_skeleton.rs`, `linux_overlay.rs`) | **macOS `linux`:** additional `-50 ms` (brings `--no-capture` well **sub-50ms**!). **Linux `linux`:** `-150–200 ms` on `mount`. | Preserve stale-file isolation (`[RB-3]`), `dist/` preservation, and `node_modules` ownership probes (never do in-place checksum mutation of writable `node_modules`). |
| **5** | **Replace `mount_pre_snapshot` + `capture_writes` full-tree walk on macOS capture-ON with `git status` / mtime-filtered incremental scan or persistent warm Slot reuse** | Bottleneck A (capture-ON path on large repos) | **macOS `linux` capture-ON:** `390 ms -> ~100–130 ms` (**3–4x**). | Must preserve exact capture semantics for untracked files, symlinks, exec-bit changes, deletions, and hard-link safety. |

---

## 5. Achievable Targets (Grounded in Measurements)

- **Small & medium repos (`ripgrep`, `vue` with `node_modules`):** **Sub-50 ms** warm one-shot overhead on both macOS and Linux (down from 169–200 ms on `vue_with_deps`), and **<10–30 ms** leased.
- **Large repos (`torvalds/linux`, 97k files):**
  - `--no-capture` warm one-shot: **Sub-100 ms** on macOS (down from 478 ms single / 2,634 ms 4x concurrent) and **<200–300 ms** on Linux (down from 1,867 ms / 5,282 ms 4x concurrent).
  - Leased warm execution: already **7.0 ms** (Linux) and **41.4 ms** (macOS).

---

## 6. Phase 2 Before vs. After Measurements (PRs #40, #42, #43)

**After-optimization raw data:**
- macOS: [mac_after_pr2.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/mac_after_pr2.json)
- Linux: [linux_after_pr2_pr3.json](file:///Users/tyler/repos/vepo/research/2026-12-15-warm-overhead-perf/linux_after_pr2_pr3.json)

### macOS / APFS (`rmac`, wall p50 ms)

| Repo / Mode | Baseline | After (PR #42) | Speedup | Key Phase Delta |
|---|---:|---:|---:|---|
| **`vue_with_deps` warm capture-ON** | 168.9 | **25.0** | **6.8x** | `run_mount_total`: 142.0 ms -> **9.6 ms** (14.8x) |
| **`vue_with_deps` warm `--no-capture`** | 176.0 | **25.2** | **7.0x** | `mount_sync_deps`: 136.2 ms -> <0.5 ms |
| **`vue_with_deps` cross-Delta** | 200.1 | **36.2** | **5.5x** | Beats Git retained worktree (28.0 ms) on same-Delta |
| **`vue_with_deps` 4x concurrent** | 209.6 (p95 230.5) | **41.4** (p95 61.3) | **5.1x** | Zero `git ls-tree` fork storms |
| **`linux` warm capture-ON** | 476.4 | **285.3** | **1.67x** | `run_lift_commit`: 86.3 ms -> <0.5 ms; `run_capture_writes`: 208.7 -> 125.0 ms |
| **`linux` warm `--no-capture`** | 477.8 | **280.0** | **1.71x** | -197.8 ms saved |
| **`linux` 4x concurrent** | 2,634.3 | **2,101.7** | **1.25x** | -532.6 ms saved |
| **`ripgrep` warm capture-ON** | 24.2 | **24.3** | 1.00x | No regression (noise floor) |

### Linux / ext4 (GCP `e2-standard-8`, wall p50 ms)

| Repo / Mode | Baseline | After (PR #42 + #43) | Speedup | Key Phase Delta |
|---|---:|---:|---:|---|
| **`linux` warm capture-ON** | 1,866.8 | **367.9** | **5.07x** | `run_exec_total`: 1,434.7 -> **23.8 ms** (60x); `unmount`: 55.5 -> <0.5 ms |
| **`linux` warm `--no-capture`** | 1,866.6 | **371.7** | **5.02x** | -1,495 ms saved |
| **`linux` cross-Delta** | 1,858.4 | **365.1** | **5.09x** | -1,493 ms saved |
| **`linux` 4x concurrent** | 5,281.6 (p95 5,319.4) | **512.0** (p95 535.5) | **10.3x** | `run_exec_total`: 4,754.5 -> **38.1 ms** (125x!) |
| **`ripgrep` warm capture-ON** | 42.1 | **39.4** | **1.07x** | `run_mount_total`: 6.8 -> 4.6 ms |
| **`vue` warm capture-ON** | 47.4 | **49.2** | 0.96x | Within run-to-run VM noise (+1.8 ms, `git_retained_worktree` also +1.6 ms) |
| **`linux` warm leased** | 7.0 | **6.6** | 1.06x | Still sub-10 ms |

