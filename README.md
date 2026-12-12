# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Run many coding agents against one repository. Keep their changes independent, reuse execution environments, and verify combinations before landing.**

Save edits as a lightweight Delta. Open a warm Slot to run tools without touching your host working tree or duplicating `node_modules`. Compose Deltas algebraically across AST declarations and structured files, verify combinations with `vepo queue`, and land only what passes.

## How it works

vepo separates **change representation** from **execution**:

- **Change representation:** A content-addressed DAG of semantic **Deltas** (Tree-sitter CST operations across TS/JS, Vue SFC, Rust, Python, Go, Ruby, Swift, plus JSON, TOML, `.ipynb`, and 2-level YAML / `pnpm-lock.yaml` up to 32 MiB, with anchored text and blob fallback). Deltas are kilobytes, compose algebraically across declarations, imports, and structured keys, and require no directory on disk.
- **Execution:** An on-demand **Slot** (`project(base, Δ…)` via APFS `clonefile(2)` warm slots on macOS or `overlayfs` on Linux) that keeps dependencies warm, captures source writes back into the Delta, and caches build artifacts per Delta. Run auto uses Linux Overlay or macOS skeleton. FSKit is explicit. Linux FUSE is a target. See [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md).

## How it compares

Directory separation provides a separate working tree per agent; it is not VM isolation.

| | **vepo** | `git worktree` | Worktrunk | jj | Mergiraf |
|---|:-:|:-:|:-:|:-:|:-:|
| Separate working view without cloning | ✅ | ✅ | ✅ | ✅ | - |
| Dependencies already warm | ✅ | - | ✅ | - | - |
| Edit without a checkout | ✅ | - | - | - | - |
| Code-aware merging | ✅ | - | - | ✅¹ | ✅ |
| Speculative merge queue | ✅ | - | - | - | - |

<sub>¹ Via Mergiraf integration.</sub>

## Benchmarks

Historical comparison measurements (Apple M4, macOS 15.8, vepo v0.1.0). Note that `vepo` creates four Delta refs (`delta_create`), while peers create four checked-out directories (`worktree_add` / copy); disk for `vepo` counts `Objects + database only` (excluding shared warm slot cache):

| | Create four Delta refs (vepo) or directories (peers) | Disk (Objects + database only for vepo; `du` for peers) | Merge conflicts | Avg merge | Warm deps |
|---|---:|---:|:-:|---:|:-:|
| **vepo** | **49 ms** | **56 KiB** | **0 / 3** | **12 ms** | ✅ |
| `git worktree` | 182 ms | 720 KiB¹ | 2 / 3 | 28 ms | - |
| CoW clone (`cp -c`) | 3.16 s | 33.1 MiB² | 2 / 3 | 68 ms | ✅ |
| Full copy (`cp -R`) | 5.65 s | 33.1 MiB | 2 / 3 | 38 ms | ✅ |

<sub>4 agents · 2,000-file `node_modules` (8.3 MiB base repo) · ¹ excludes `node_modules` · ² logical size (APFS shared blocks) · [methodology](docs/COMPARISON.md) · [reproduce](scripts/compare.py)</sub>

**Everyday single-repo operations** (measured on Apple M4, macOS 15.8.3, commit `4139555`, 3,000-file TypeScript monorepo, **33 / 33** performance gates passing):

| Operation | Measured (`4139555`) | Notes |
|---|---:|---|
| 4-agent warm slot wave (`vepo slot create`) | **33.1 ms** | `162.7 ms` cold 4-agent wave; `11.1 ms` clean `slot sync` |
| Warm isolated run (`vepo run`) | **41.5 ms** | `15.9 ms` leased `--no-capture`, `25.6 ms` leased with capture |
| Code search (`vepo grep`) | **7.9 ms** | `0.54 ms` over persistent MCP (`VTR7` mmap trigram index; `--def` symbol jump) |
| Symbol & range reads (`vepo read`) | **0.04-0.05 ms** | `VSYM2` mmap symbol/outline index (`--symbol`, `--outline`, `--lines`) |
| Large artifact write | **14.0 ms** / **25.1 ms** | 10 MB JSON, 50 MB binary via `clonefile` |
| Storage & reclamation | **1.19 MB** | 100 deltas / 500 edits, `100%` unreferenced CAS reclaimed by `vepo gc` |
| Merge quality (`scripts/merge_replay_bench.py`) | **14 / 14** controlled · **155 / 186** 5-lang OSS | `55 / 55` `psf/requests` (`54 / 55` Git), `16 / 16` `cobra`, `24 / 31` `serde` (`0` reg), `100%` A+B/B+A symmetry |
| 16-candidate workload (`scripts/agent_workload_bench.py`) | **1.03 s** · **14 / 14** verified · **0** conflicts | vs pooled `git worktree`: `2.74 s`, `10 / 14` verified, `4` conflicts, `8.3 MB` disk (`1.1 MB` for vepo incl. warm cache) |

<sub>Measured on Apple M4, macOS 15.8.3 · also validated on 4 real OSS repos (`BurntSushi/ripgrep`, `colinhacks/zod`, `fastapi/fastapi`, `vuejs/core` via [scripts/oss_workflow_qa.py](scripts/oss_workflow_qa.py): 100% zero-env `rg` fast-path hit rate, 0 conflicts on parallel compose + `pnpm-lock.yaml`, 0 host mutations) · [all 33 performance gates](docs/PERFORMANCE_TARGETS.md) · [reproduce](scripts/perf_gate.py) · [merge replay](scripts/merge_replay_bench.py) · [multi-agent workload](scripts/agent_workload_bench.py) · [release verification evidence](docs/RELEASE_EVIDENCE.md)</sub>

## Example

**Everyday isolated loop:** run an agent and test suite against a virtual view without touching your working tree, then inspect the semantic diff and land it:

```console
$ vepo new fix-auth
$ vepo run fix-auth -- codex "fix token expiry in src/auth.ts"
$ vepo run fix-auth --readonly tests/ -- pnpm test   # Request read-only protection for existing tests/ (see platform requirements)
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth                                  # apply cleanly to HEAD
```

Platform requirements for `--readonly`: Linux requires a working mount namespace. On macOS the skeleton uses Seatbelt when enabled. If nested Seatbelt is unavailable, vepo can warn and continue without its inner policy. Kernel enforcement depends on how you launch the command.

**When multiple deltas touch the same file** (`math.py`), plain `git merge` conflicts. `vepo` composes per declaration, verifies the combined tree, and lands it:

```console
$ vepo compose agent-a agent-b --as both
Composed -> ff1a1d3a0750 (4 ops, 0 conflicts)

$ vepo diff both --ops-only
  [T1] math.py :: decl:add#body
  [T1] math.py :: decl:div#body
  [T1] math.py :: decl:mul#body
  [T1] math.py :: decl:sub#body

$ vepo queue --land agent-a agent-b -- pytest
Queue summary (pinned 9e0fdefbb615): accepted=[agent-a, agent-b] solo_failed=[] incompatible=0
Landed verified tree -> HEAD (c5cc3f7ac631)
```

## Install

Requires Rust on macOS (APFS) or Linux (`overlayfs`):

```bash
cargo install --git https://github.com/perintyler/vepo vepo-cli
```

Or build from source and link `vepo` onto your `PATH`:

```bash
git clone https://github.com/perintyler/vepo && cd vepo
cargo build --release
ln -sf "$(pwd)/target/release/vepo" ~/.local/bin/vepo
```

## Usage

**Per-repository opt-in and agent setup:**

Initialize `vepo` in each repository you want to opt in, then install your agent harness integration:

```bash
vepo init                                             # opt in per repository (or `vepo init --detect`)
vepo setup codex --global                             # Codex CLI shim + hooks + lazy read-only MCP
vepo setup claude                                     # Claude Code WorktreeCreate / WorktreeRemove hooks + MCP
vepo setup rg                                         # optional ripgrep fast-path shim (auto-discovers slots)
vepo setup cursor                                     # Also supports: all, codex-app, t3code, windsurf, zed, vscode, opencode, gemini, merge-driver
vepo doctor                                           # verify shims, repo opt-in, active slots, indexes, and backend readiness
```

When launching Codex via the shim, check for the `[vepo] workspace ready` banner to confirm you are running inside a Slot. Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta` without extra environment setup, and global `vepo mcp` never creates `.vepo/` in non-opted-in repos. To bypass the Codex shim explicitly for a single command, pass `-C <dir>` or set `VEPO_NO_SHIM=1`.

**Give any agent an instant, dependency-warm Slot without touching your checkout (`vepo slot`):**

```bash
SLOT=$(vepo slot create feat-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove feat-a && vepo diff feat-a --tool delta
```

**Or pin a background live mount for Cursor / VS Code / Zed (`vepo mount`):**

```bash
vepo mount feat-a --daemon                            # opens a live bidirectional workspace in `.vepo/mounts/feat-a`
vepo mount feat-a --switch feat-b                     # switch Deltas in-place without reopening your IDE
vepo unmount feat-a
```

Autosave is best effort. Checkpoint before ending a session. Uncheckpointed edits can be discarded after a crash.

**Or drive deltas directly:**

```bash
vepo init --detect                                    # detect .env, workspaces, and services into vepo.toml
vepo new feat-a
vepo run feat-a --readonly tests/ -- pnpm test        # Request read-only protection for existing tests/ (see platform requirements)
vepo try feat-a -- pnpm dev                           # live-synced local preview
vepo queue --auto-rebase --regen-lockfiles --land --delete feat-a feat-b -- pnpm test
vepo export feat-a --branch pr-a --merge-parent origin/main
vepo mcp                                              # expose all tools over MCP (stdio)
```

Run `vepo --help` for core commands, or `vepo help-all` for Direct Mode (`read`, `grep`, `symbols`, `edit`), leases, history, and `op log`.

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md): Delta DAG, three-tier lifter, composition algebra, and projectors
- [docs/COMPARISON.md](docs/COMPARISON.md): Full ecosystem comparison and benchmark methodology
- [docs/PERFORMANCE_TARGETS.md](docs/PERFORMANCE_TARGETS.md): All 33 performance, large-artifact, and disk targets
- [docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md): What was verified for this revision (CI jobs, runner/backend matrix, OS enforcement scope)
- [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md): Harness integrations
- [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md): Hooks, MCP, and `vepo merge-driver`
- [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md): macOS 15.4+ FSKit and Linux FUSE VFS architecture
- [docs/V2_ROADMAP.md](docs/V2_ROADMAP.md): v2 strategic roadmap, monorepo targets, and workflow integration plan

## License

[GPL-3.0](LICENSE)
