# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Save edits as a Delta. Open a Slot to run tools. Compose Deltas before testing.**

Work with Git repositories without cloning directories, juggling worktrees, or duplicating `node_modules`. Run a coding agent (or your own commands) inside an instant, dependency-warm virtual view while your host working tree stays untouched. Review the diff afterward and land it when ready. Because changes live as kilobyte-sized semantic Deltas instead of copied folders, the same workflow scales from a single agent to parallel multi-agent runs with AST-level merging.

## How it works

vepo separates **change representation** from **execution**:

- **Change representation:** A content-addressed DAG of semantic **Deltas** (Tree-sitter CST operations with anchored text and blob fallback). Deltas are kilobytes, compose algebraically across declarations, imports, and JSON/TOML keys, and require no directory on disk.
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

**Everyday single-repo operations** (historical Apple M4 measurements on a 3,000-file TypeScript monorepo; current index formats use `VTR7` and `VSYM2`):

| Operation | Measured (historical) | Notes |
|---|---:|---|
| Warm isolated run (`vepo run`) | **40 ms** | `19.7 ms` leased `--no-capture`, deps stay warm |
| Code search (`vepo grep`) | **8.0 ms** | `0.27 ms` over persistent MCP (historical `VTR6` Bloom trigram index; current format is `VTR7`, `--def` symbol jump) |
| Symbol & range reads (`vepo read`) | **0.02-0.04 ms** | Historical `VSYM1` symbol/outline index; current format is `VSYM2` (`--symbol`, `--outline`, `--lines`) |
| Large artifact write | **13.7 ms** / **20.8 ms** | 10 MB JSON (~730 MB/s), 50 MB binary (~2.4 GB/s via `clonefile`) |
| Storage & reclamation | **1.19 MB** | 100 deltas / 500 edits, `100%` unreferenced CAS reclaimed by `vepo gc` |

<sub>Historical measurements on Apple M4, macOS 15.8, vepo v0.1.0 · [all 33 performance gates](docs/PERFORMANCE_TARGETS.md) · [reproduce](scripts/perf_gate.py) · [release verification evidence](docs/RELEASE_EVIDENCE.md)</sub>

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

Or build from source to also link the optional Codex and Worktrunk launchers (`scripts/vepo-codex`, `scripts/vepo-wt`):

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
vepo setup codex                                      # Codex CLI shim + hooks; verify `[vepo] workspace ready` banner on launch
vepo setup claude                                     # Claude Code WorktreeCreate / WorktreeRemove events
vepo setup rg                                         # optional separate ripgrep parity shim
vepo setup cursor                                     # Also supports: all, codex-app, t3code, windsurf, zed, vscode, opencode, gemini
```

When launching Codex via the shim, check for the `[vepo] workspace ready` banner to confirm you are running inside a Slot. To bypass the shim explicitly for a single command, pass `-C <dir>` or set `VEPO_NO_SHIM=1`.

**Give any agent an instant, dependency-warm Slot without touching your checkout (`vepo slot`):**

```bash
SLOT=$(vepo slot create feat-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove feat-a && vepo diff feat-a --tool delta
```

Autosave is best effort. Checkpoint before ending a session. Uncheckpointed edits can be discarded after a crash.

**Or drive deltas directly:**

```bash
vepo init --detect                                    # detect .env, workspaces, and services into vepo.toml
vepo new feat-a
vepo run feat-a --readonly tests/ -- pnpm test        # Request read-only protection for existing tests/ (see platform requirements)
vepo try feat-a -- pnpm dev                           # live-synced local preview
vepo queue --land --delete feat-a feat-b -- pnpm test # verify and land one or many deltas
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
