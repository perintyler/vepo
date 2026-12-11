# How `vepo` Compares to Alternatives

`vepo` separates **Change Representation (Composable Semantic Deltas)** from **Execution Projection (Ephemeral Virtual Checkouts)**.

Almost every existing tool in the ecosystem solves only **one half** of the parallel coding agent problem:
1. **Change-layer tools** (`jj`, GitButler, Pijul, Mergiraf, Weave) improve branching, history, or merging—but still rely on physical checkouts or a single shared directory when running tests.
2. **Execution-layer tools** (`git worktree`, CoW clones, `AgentFS`, `camelFS`, `container-use`, `moo`, E2B/Sprites/Modal) isolate filesystems or runtimes—but treat code as opaque bytes/Git commits, leaving you with line-based merge conflicts and full-checkout overhead for simple edits.

`vepo` unifies both halves in a single local-first primitive (CLI + 18-tool MCP server).

---

## 1. Ecosystem Comparison Matrix

| Approach / Tool | Category | Spawn Speed | Disk Overhead | Warm Build Cache / Deps | Zero-Checkout Direct Edits | Semantic / AST Merge | Native Local Speed | Kernel / Process / Port Isolation | Git-Native Export | Best At / Primary Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`vepo`** | **Semantic Delta + Ephemeral VFS** | **~0 ms** (Delta) / **~5 ms** (warm slot) / **26–39 ms** (5k-file leased run) / **~3 ms** (Linux overlay) | **~KB** (checkpointed CAS deltas + LRU-capped `VEPO_MAX_CACHE_GB` pools) | **Yes** (keyed `dep_env_key` `node_modules`, `--keep-artifacts`, per-slot `CARGO_TARGET_DIR`, Python `PYTHONPATH`) | **Yes** (`read` w/ BLAKE3 CAS, indexed `grep`, `symbols`, `edit --batch`, `mv`, `rm`, 18-tool MCP) | **Yes** (Tree-sitter CST + LCA sibling-revert + per-specifier JS/TS imports + JSON/TOML order-preserving + `.ipynb` + rename-following + Speculative Land Queue) | **Yes** (host native; optional `mac-vm` / `remote-overlay`) | **Partial–Strong** (Seatbelt `--readonly`, `[services.*]` ephemeral Postgres/Compose, `VEPO_PORT_OFFSET`, Linux net/mount ns; full VM via `mac-vm`) | **Yes** (`vepo land` / `export --append` via batched plumbing) | Unifies change representation and ephemeral execution with `op log`/`undo` and live `serve`/`mount` handoff. *Limit:* macOS cold-skeleton path-invariance for CMake/hardcoded paths needs FSKit or `--backend mac-vm`; pipe-only streaming (no PTY yet); no cloud GPU fleet. |
| **`git worktree`** | Git Native | Seconds–minutes | High (untracked deps duplicated) | **No** (cold builds & reinstall per worktree) | No | No (line-based `ort`) | Yes | **None** (shared ports, DB, host FS) | Yes (native) | Zero extra dependencies. *Limit:* Cold builds, workspace sprawl, can't check out same branch twice, line-merge conflicts. |
| **Recycled Worktree Pool** | Git Pattern | ~100 ms–2 s (branch switch) | High (N pre-warmed dirs) | **Yes** (reused) | No | No | Yes | **None** | Yes | Avoids `node_modules` metadata bottleneck. *Limit:* Fixed pool size, stale state leaks between runs, manual orchestration. |
| **Worktrunk (`wt`) / Conductor / Superset (Paradev)** | Worktree Orchestrators / UI Layer | Seconds (worktree + hooks) | Medium–High (worktree per agent) | Hook-dependent | No | No | Yes | **Partial** (port allocation / env hooks) | Yes | Best UX for humans managing 5–20 CLI agents in parallel. *Limit:* Wraps `git worktree` underneath (disk/cold-build/line-merge limits remain). Higher-level UI/workflow layers can sit *on top* of `vepo` (see `scripts/vepo-wt`). |
| **Raw CoW Clones** (`cp -c -R` / `--reflink`) | Filesystem CoW | 1–10 s (metadata-bound) | Low initially (grows on write) | **Yes** | No | No | Yes | **None** (copies `.env`, collides on DB/ports) | Manual (`git fetch` from sibling dir) | Fast warm Rust/C++ `target/` on APFS/Btrfs. *Limit:* Slow on huge `node_modules` file counts, breaks hardcoded paths (`.venv`), separate `.git`, no ext4 support. |
| **Riftri / Parhel** | CoW-Backed Worktrees | Sub-second–seconds | Low | **Yes** (CoW deps) | No | No | Yes | **None** | Yes (linked worktree) | Combines shared `.git` with CoW untracked dirs. *Limit:* Still full checkouts on disk, no semantic merge, no sandbox/anti-cheat, metadata-bound on huge trees. |
| **Turso `AgentFS`** | Agent VFS / CoW Overlay | Milliseconds | Low (SQLite/CoW upper layer) | **Yes** (lower layer) | Partial (VFS API) | **No** (raw file/byte diffs) | Yes | **FS Sandbox** (host untouched; no port/DB isolation) | Manual / external | Clean, auditable SQLite-backed CoW sandbox for arbitrary agent FS actions. *Limit:* Filesystem-only—no semantic change algebra, no multi-agent composition, no Git plumbing. |
| **`camelFS` / `camelRun`** | Cloud Agent VFS (FUSE + OverlayFS) | Milliseconds | Low (CAS + CoW forks) | **Yes** | Partial | **No** (Git/blob level) | Linux / Cloud VM | **Strong** (VM + OverlayFS) | Yes | Cloud-native multi-tenant CoW lineage for parallel sub-agents. *Limit:* Cloud/Linux-centric; no AST/semantic delta composition. |
| **Meta `EdenFS` + Sapling** | Monorepo VFS + VCS | Instant (virtual mount) | Minimal (lazy hydration) | N/A (monorepo infra) | No (POSIX mount) | No | Yes | **None** | Git-compatible (Sapling) | Handles 10M+ file monorepos effortlessly. *Limit:* Heavy FUSE/daemon infrastructure; built for Meta-scale monorepos, not lightweight multi-agent delta composition. |
| **Jujutsu (`jj`)** | Next-Gen VCS | ~10–100 ms (workspaces) | Medium (full working copies) | **No** (like worktrees) | No (working copy is a commit) | **First-class conflicts** (line-based, non-blocking) | Yes | **None** | Yes (colocated Git) | Best-in-class undo (`jj undo`), revsets, auto-rebase, and first-class conflict objects. *Limit:* Relies on physical checkouts & line-based diffs; no ephemeral execution/sandbox layer. |
| **GitButler (`but`)** | Virtual Branches over Git | Instant | **None** (1 working dir) | **Yes** (shared dir) | No | Hunk-level routing (not AST) | Yes | **None** (agents share 1 dir) | Yes (native Git) | Great for organizing concurrent edits into stacked branches in one folder. *Limit:* Cannot run parallel conflicting builds/tests simultaneously because all lanes share one physical working directory. |
| **Pijul** | Patch-Theory VCS | Fast | Medium | No | No | **Patch theory** (commuting text hunks) | Yes | **None** | **No** (non-Git) | Mathematically sound commuting patches. *Limit:* Not Git-compatible, text-level (not AST/CST), no virtual checkout or agent sandbox. |
| **Mergiraf / Weave** | AST / Semantic Merge Drivers | N/A (merge-time only) | N/A | N/A | No (Weave has MCP entity claims) | **Yes** (Tree-sitter AST / entity-level) | Yes | **None** | Yes (Git merge driver) | Eliminates spurious Git merge conflicts for parallel branches; Weave adds entity-level CRDT claims + MCP. *Limit:* Merge-only—does not solve checkout, warm cache, or isolated execution. |
| **Dagger `container-use`** | Containers + Worktrees + MCP | Seconds (container boot) | Medium–High | Cached container layers | No | No | Near-native (Linux) / VM-overhead (macOS) | **Strong** (container FS, network, processes, ports) | Yes (Git branches) | Full environment isolation (DBs, services, packages) with MCP out of the box. *Limit:* Docker daemon overhead, slower inner loop on macOS, line-based merges. |
| **Local CoW MicroVMs (`moo`)** | MicroVM + CoW Snapshots | Sub-second fork | Low (CoW disk) | **Yes** (baked into VM snapshot) | No | No | Near-native (Apple Silicon HVF) | **Very Strong** (dedicated kernel, DB, ports, services) | Yes (tied to Git SHA) | Full-stack isolation (DB migrations + services + code) forked in <1s locally. *Limit:* Heavy image management, no zero-checkout mode or semantic merge. |
| **E2B / Fly Sprites / Modal / Daytona** | Cloud MicroVMs / Sandboxes | ~150 ms–2 s (snapshot resume) | Remote (zero local disk) | **Yes** (pre-baked snapshots) | No (remote FS API) | No | Remote latency | **Strongest** (Firecracker / gVisor hardware isolation, GPUs on Modal/Daytona) | Manual (`git push`/patches) | Untrusted code execution at cloud scale, bursty billing (Sprites), RAM pause/resume (E2B), GPUs (Modal). *Limit:* Network latency, cloud cost, no local-first instant editing or semantic composition. |

### Where Alternatives Still Beat `vepo`
- **True zero-copy kernel VFS on macOS (`EdenFS` / `camelFS` / FSKit):** `vepo`'s `mac-skeleton` + `vepo lease` is fast once warm (5–40 ms), but cold builds on 50k+ file monorepos still materialize a skeleton directory and expose a slot path rather than `<repo_root>` (relevant for path-sensitive toolchains like CMake). Planned long-term fix: macOS 15.4+ FSKit (`docs/VFS_ARCHITECTURE.md`).
- **Interactive PTY / TUI sessions:** `vepo run` streams stdout/stderr live via pipes, not a real PTY, so interactive `isatty()` TUIs (watch modes, debuggers) don't get full TTY ergonomics yet.
- **Broader ecosystem tuning beyond JS/TS/Rust/Python:** Go, Java/Gradle, Swift/Xcode, C/C++ (CMake/ccache), and Ruby/Bundler build caches are not yet deeply exercised in QA pipelines.
- **Untrusted / hostile code execution & cloud GPUs (intentional non-goal):** Firecracker cloud microVMs (**E2B**, **Fly Sprites**, **Modal**) provide hardware-level kernel isolation and GPU fleets that local primitives aren't meant to replace.
- **Full OS/kernel-snapshot service stacks (`moo` / `container-use`):** `vepo`'s declarative `[services.*]` handles ephemeral Postgres/Compose/SQLite dev services well, but doesn't snapshot entire VM kernels + RAM.

---

## 2. Repeatable Benchmarks & Closed-Loop QA

Reproduce head-to-head comparisons or the full 4-pipeline QA Scorecard at any time:

```bash
# Head-to-head vs git worktree / CoW clone / full copy:
python3 scripts/compare.py --agents 4 --dep-files 2000

# Full Closed-Loop QA Scorecard (Monorepo, 4-Agent MCP + Queue, Rust/Python/5k Scale, Chaos/Handoff):
python3 scripts/qa_pipeline.py --vepo ./target/release/vepo
```

### Reference Closed-Loop QA Run (`8d95158`, Apple Silicon `arm64`, 12/12 PASS in 21s)

| Workload | Measured | Budget |
| :--- | ---: | ---: |
| Warm monorepo mount (`vepo run --no-capture`) | **4.0–5.0 ms** | 200 ms |
| Atomic MCP `vepo_batch_edit` (2 files + BLAKE3 CAS) | **3.0–8.2 ms** | 150 ms |
| Warm Rust `cargo test` across a new commit (`CARGO_TARGET_DIR`) | **123–139 ms** | 4,000 ms |
| 5,000-file leased `cat` (`vepo lease`) | **25.8–39.2 ms** | 120 ms |
| 5,000-file 4-agent parallel leased wave | **55.6–56.5 ms** | 300 ms |
| 5,000-file indexed broad grep miss (trigram index) | **21.0–40.2 ms** | 40 ms |
| 5,000-file scoped 1-file grep miss | **12.9–23.8 ms** | 40 ms |
| 32-file batched Git export (`vepo export`) | **151–156 ms** | 500 ms |
| Post-GC `~/.cache/vepo/skeletons` disk delta | **0.0 MB** | — |

### Reference Head-to-Head (`Darwin 24.0.0`, Apple Silicon `arm64`, 4 agents, 40 source files, 2,000 `node_modules` files, 8.3 MiB base repo)

| Approach | Spawn All (4 agents) | Avg Spawn / Agent | Warm `node_modules` | Cold / Warm Exec | Disk Footprint (`du`) | Parallel Merge Conflicts (3 scenarios) | Avg Merge Time |
| :--- | ---: | ---: | :--- | ---: | :--- | :---: | ---: |
| **vepo** | **182.8 ms** | **45.7 ms** | **Yes (shallow symlink)** | 64.7 ms / 53.2 ms | **44 KiB deltas** (232 KiB w/ slot) | **0 / 3** | **18.0 ms** |
| **git worktree** | 266.4 ms | 66.6 ms | No (missing `node_modules`) | 16.4 ms | 720 KiB (no deps) | **2 / 3** | 28.1 ms |
| **CoW clone (`cp -c`)** | 3.98 s | 995.7 ms | Yes (cloned) | 33.2 ms | 33.1 MiB logical (shared blocks) | **2 / 3** | 42.7 ms |
| **Full copy (`cp -R`)** | 11.57 s | 2.89 s | Yes (copied) | 22.1 ms | 33.1 MiB physical | **2 / 3** | 53.8 ms |

**Merge Scenarios Tested:**
1. **Same symbol, doc vs. body:** Agent A updates JSDoc on `processOrder`; Agent B updates its body (adjacent lines).
2. **Same insertion point:** Agent A appends `helperA()`; Agent B appends `helperB()` at the end of `src/service.ts`.
3. **Structured JSON:** Agent A adds `"lint"` to `package.json` `scripts`; Agent B adds `"bench"` to `package.json` `scripts`.
