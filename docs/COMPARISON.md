# How `vepo` Compares to Alternatives

`vepo` separates **Change Representation (Composable Semantic Deltas)** from **Execution Projection (Ephemeral Virtual Checkouts)**.

Almost every existing tool in the ecosystem solves only **one half** of the problem of working on several lines of work at once:
1. **Change-layer tools** (`jj`, GitButler, Pijul, Mergiraf, Ataraxy Weave/`sem`/`land`) improve branching, history, or merging—but still rely on physical checkouts or a single shared directory when running tests.
2. **Execution-layer tools** (`git worktree`, CoW clones, `AgentFS`, `camelFS`, `Docker Sandboxes`, Claude Code `sandbox-runtime`, `moo`, E2B/Sprites/Modal) isolate filesystems or runtimes—but treat code as opaque bytes/Git commits, leaving you with line-based merge conflicts and full-checkout overhead for simple edits.

`vepo` unifies both halves in a single local-first primitive (CLI + 19-tool MCP server), with `vepo verify` / `vepo queue` as the differentiating workflow: compose N agents' deltas, test the exact candidate tree, report which combinations are compatible, and land the result with `vepo land`. A passing `vepo verify` is a diagnostic and does not authorize landing, and automatic publication from the queue (`vepo queue --land`) is currently unavailable.

---

## 1. Ecosystem Comparison Matrix

| Approach / Tool | Category | Spawn Speed | Disk Overhead | Warm Build Cache / Deps | Zero-Checkout Direct Edits | Semantic / AST Merge | Native Local Speed | Kernel / Process / Port Isolation | Git-Native Export | Best At / Primary Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`vepo`** | **Semantic Delta + Ephemeral VFS** | **~8 ms** to start a Delta and record one edit (8.1 ms, Linux kernel) / runnable Slot: **222 ms** for 4 on vuejs/core, **312 ms** warm and **3.95 s** cold for 1 on the Linux kernel (see [BENCHMARKS.md](BENCHMARKS.md#current-verdicts)) | **~KB** (checkpointed CAS deltas + LRU-capped `VEPO_MAX_CACHE_GB` pools) | **Yes** (keyed `dep_env_key` `node_modules`, `--keep-artifacts`, per-slot `CARGO_TARGET_DIR`, Python `PYTHONPATH`, Go/C++/Gradle caches) | **Yes** (`read` w/ BLAKE3 CAS, indexed `grep`, `symbols`, `edit --batch`, `mv`, `rm`, 19-tool MCP) | **Yes** (round-trip-gated Tree-sitter CST + N-way `diff3` inside `ReplaceDecl` + LCA sibling-revert + per-specifier JS/TS imports + lossless `toml_edit` TOML + `.ipynb` + rename-following + `vepo queue` combination checks) | **Yes** (host native; explicit `--backend mac-vm --vm <name>` or `remote`) | **Scoped local isolation** (macOS Seatbelt denies writes to `repo_root` + linked-worktree `.git` + `--readonly`, while `$HOME`/network stay host-accessible; Linux mount/net ns; full VM via explicit `--backend mac-vm`) | **Yes** (`vepo land` / `export --append --push` via batched plumbing) | Unifies change representation and ephemeral execution with `op log`/`undo` and live `serve`/`mount` handoff. *Limit:* macOS cold-skeleton path-invariance needs FSKit or explicit `--backend mac-vm`; no cloud GPU fleet. |
| **`git worktree`** | Git Native | Seconds–minutes | High (untracked deps duplicated) | **No** (cold builds & reinstall per worktree) | No | No (line-based `ort`) | Yes | **None** (shared ports, DB, host FS) | Yes (native) | Zero extra dependencies. *Limit:* Cold builds, workspace sprawl, can't check out same branch twice, line-merge conflicts. |
| **Worktrunk (`wt`)** | Worktree Orchestrator | Sub-second–seconds | Low–Medium | **Yes** (built-in reflink `copy-ignored`) | No | No | Yes | **Partial** (built-in `hash_port` + hooks) | Yes | Fast, ergonomic CLI worktree manager with built-in reflink copy and port hashing. *Limit:* Still physical worktrees on disk, line-based merges. |
| **Paradev (formerly Superset) / Conductor / Orca / T3 Code / Herdr** | Agent Control-Plane UIs | Seconds (worktree + hooks) | Medium–High (worktree per agent) | Tool-dependent | No | No | Yes | **Partial** (port/env hooks) | Yes | Higher-level human GUI orchestration across 5–20 parallel agents (note: Conductor Cloud shut down after Meta deal). *Limit:* UI/workflow layers over `git worktree`—could sit *on top* of `vepo`. |
| **Rift / Riftri / Parhel** | CoW-Backed Worktrees | Sub-second–seconds | Low | **Yes** (CoW deps) | No | No | Yes | **None** | Yes (linked worktree) | Combines shared `.git` with CoW untracked dirs. *Limit:* Still full checkouts on disk, no semantic merge or speculative land queue. |
| **Turso `AgentFS`** | Agent VFS / CoW Overlay | Milliseconds | Low (SQLite/CoW upper layer) | **Yes** (lower layer) | Partial (VFS API) | **No** (raw file/byte diffs) | Yes | **FS Sandbox** (host untouched; no port/DB isolation) | Manual / external | Clean, auditable SQLite-backed CoW sandbox for arbitrary agent FS actions. *Limit:* Filesystem-only—no semantic change algebra or Git plumbing. |
| **`camelFS` / `camelRun`** | Cloud Agent VFS (FUSE + OverlayFS) | Milliseconds | Low (CAS + CoW forks) | **Yes** | Partial | **No** (Git/blob level) | Linux / Cloud VM | **Strong** (VM + OverlayFS) | Yes | Cloud-native multi-tenant CoW lineage for parallel sub-agents. *Limit:* Cloud/Linux-centric; no AST/semantic delta composition. |
| **Meta `EdenFS` + Sapling** | Monorepo VFS + VCS | Instant (virtual mount) | Minimal (lazy hydration) | N/A (monorepo infra) | No (POSIX mount) | No | Yes | **None** | Git-compatible (Sapling) | Handles 10M+ file monorepos effortlessly. *Limit:* Heavy FUSE/daemon infrastructure; built for Meta-scale monorepos, not lightweight multi-agent delta composition. |
| **Jujutsu (`jj`)** | Next-Gen VCS | ~10–100 ms (workspaces) | Medium (full working copies) | **No** (like worktrees) | Partial (`jj file edit`, `jj run`) | **N-way conflict algebra + built-in Mergiraf** | Yes | **None** | Yes (colocated Git) | Best-in-class undo (`jj undo`), revsets, N-way first-class conflicts, and built-in Mergiraf structural merge. *Limit:* Relies on physical checkouts; no warm shared dep pool or execution sandbox. |
| **GitButler (`but`, 0.23+)** | Virtual Branches + Worktrees over Git | Instant | Low–Medium (virtual lanes + worktree support) | **Yes** (shared dir) | No | Hunk-level routing (not AST) | Yes | **None** | Yes (native Git) | Great for organizing concurrent edits into stacked branches and worktrees. *Limit:* No AST/semantic merge or ephemeral sandbox execution. |
| **Pijul** | Patch-Theory VCS | Fast | Medium | No | No | **Patch theory** (commuting text hunks) | Yes | **None** | **No** (non-Git) | Mathematically sound commuting patches. *Limit:* Not Git-compatible, text-level (not AST/CST), no virtual checkout or agent sandbox. |
| **Mergiraf / Ataraxy (`Weave` / `sem` / `land`)** | AST / Semantic Merge Drivers | N/A (merge-time only) | N/A | N/A | Partial (Weave MCP entity claims) | **Yes** (Tree-sitter AST / entity-level) | Yes | **None** | Yes (Git merge driver) | Eliminates spurious Git merge conflicts for parallel branches; Ataraxy adds entity-level claims and landing tooling. *Limit:* Merge-layer only—does not solve checkout, warm cache, or isolated execution. |
| **Docker Sandboxes / Claude Code `sandbox-runtime` / Dagger `container-use` *(archived 2026-12-03)*** | Container & OS Sandboxes | Sub-second–seconds | Medium–High | Cached layers | No | No | Native (Linux) / VM-overhead (macOS) | **Strong** (container/OS FS, network, processes, ports) | Yes (Git branches) | Strong process/network/filesystem sandboxing for untrusted tool execution. *Limit:* Slower inner loop on macOS, line-based merges; `container-use` is archived. |
| **Local CoW MicroVMs (`moo`)** | MicroVM + CoW Snapshots | Sub-second fork | Low (CoW disk) | **Yes** (baked into VM snapshot) | No | No | Near-native (Apple Silicon HVF) | **Very Strong** (dedicated kernel, DB, ports, services) | Yes (tied to Git SHA) | Full-stack isolation (DB migrations + services + code) forked in <1s locally. *Limit:* Heavy image management, no zero-checkout mode or semantic merge. |
| **E2B / Fly Sprites / Modal / Daytona *(OSS archived)*** | Cloud Sandboxes & MicroVMs | ~150 ms–2 s (snapshot resume) | Remote (zero local disk) | **Yes** (pre-baked snapshots) | No (remote FS API) | No | Remote latency | **Strongest** (Firecracker hardware VMs; gVisor userspace kernel sandbox; GPUs on Modal) | Manual (`git push`/patches) | Untrusted code execution at cloud scale, bursty billing (Sprites), RAM pause/resume (E2B), GPUs (Modal). *Limit:* Network latency, cloud cost, no local-first instant editing or semantic composition. |

### Where Alternatives Still Beat `vepo`
- **True zero-copy kernel VFS on macOS (`EdenFS` / `camelFS` / FSKit):** `vepo`'s `mac-skeleton` + `vepo lease` materializes a skeleton directory and exposes a slot path rather than `<repo_root>`. On the Linux kernel repository (idle Linux VM, ext4) a cold Slot takes 3.95 s to open against 0.38 s for a sparse worktree, part of a 6–20× loss, and a warm Slot pool ties for one directory (312 vs 378 ms) and loses for four (1.42 vs 0.80 s); see [BENCHMARKS.md](BENCHMARKS.md#current-verdicts). Planned long-term fix: macOS 15.4+ FSKit (`docs/VFS_ARCHITECTURE.md`).
- **Host-wide isolation & untrusted code execution (`E2B`, `Sprites`, `Modal`, Docker Sandboxes, `moo`):** `vepo`'s macOS Seatbelt denies writes to `repo_root`, linked-worktree `.git`, and `--readonly` paths, while `$HOME` and network remain host-accessible. Untrusted code or full OS/RAM snapshots belong in VMs/containers.
- **VCS revsets & ecosystem integration (`jj`):** `jj` has richer revset queries and native `git` colocation; `vepo` can integrate alongside `jj` rather than replace it.

---

## 2. Repeatable Benchmarks & Closed-Loop QA

```bash
# Head-to-head vs git worktree / CoW clone / full copy:
python3 scripts/compare.py --agents 4 --dep-files 2000

# Full Closed-Loop QA Scorecard (Monorepo, 4-Agent MCP + Queue, Rust/Python/5k Scale, Chaos/Handoff):
python3 scripts/qa_pipeline.py --vepo ./target/release/vepo
```

### Reference Closed-Loop QA Run (`91749b2`, Apple Silicon `arm64`, 12/12 PASS)

This is a single historical run of `scripts/qa_pipeline.py` on its synthetic fixtures. Its scorecard is not stored in this repository, and it is not a head-to-head comparison. The budgets are the ones the script enforces (`BUDGETS_MS`). For current measurements on real repositories, including the losses, see [BENCHMARKS.md](BENCHMARKS.md#current-verdicts): there a one-off `vepo run` adds about 55 ms of Slot setup on macOS and 320–370 ms on ext4.

| Workload | Measured | Budget |
| :--- | ---: | ---: |
| Warm monorepo mount (`vepo run --no-capture`) | **13.0 ms** | 200 ms |
| Atomic MCP `vepo_batch_edit` (2 files + BLAKE3 CAS) | **6.2–10.6 ms** | 150 ms |
| Warm Rust `cargo test` across a new commit (`CARGO_TARGET_DIR`) | **139–395 ms** | 4,000 ms |
| 5,000-file cold skeleton build | **796–929 ms** | 3,500 ms |
| 5,000-file MCP leased `vepo_run` | **38.5 ms** | 80 ms |
| 5,000-file CLI leased `cat` (`vepo lease`) | **25.8–47.4 ms** | 120 ms |
| 5,000-file 4-agent parallel leased wave | **56.5–151.3 ms** | 300 ms |
| 64 MiB `.pyc` write-back peak RSS | **11.6 MB** | 40 MB |
| Post-GC `~/.cache/vepo/skeletons` disk delta | **0.0 MB** | — |
