# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Work with Git repositories without cloning directories, juggling worktrees, or duplicating `node_modules`.**

Run a coding agent (or your own commands) inside an instant, dependency-warm virtual view while your working tree stays untouched. Review the diff afterward and land it when ready. Because changes live as kilobyte-sized semantic Deltas instead of copied folders, the same workflow scales from a single agent to parallel multi-agent runs with AST-level merging.

## How it works

vepo separates **change representation** from **execution**:

- **Change representation:** A content-addressed DAG of semantic **Deltas** (Tree-sitter CST operations with anchored text and blob fallback). Deltas are kilobytes, compose algebraically across declarations, imports, and JSON/TOML keys, and require no directory on disk.
- **Execution:** An on-demand **virtual checkout** (`project(base, Δ…)` via APFS `clonefile(2)` warm slots on macOS or `overlayfs` on Linux) that keeps dependencies warm, captures source writes back into the delta, and caches build artifacts per delta.

## How it compares

| | **vepo** | `git worktree` | Worktrunk | jj | Mergiraf |
|---|:-:|:-:|:-:|:-:|:-:|
| Isolated view without cloning | ✅ | ✅ | ✅ | ✅ | - |
| Dependencies already warm | ✅ | - | ✅ | - | - |
| Edit without a checkout | ✅ | - | - | - | - |
| Code-aware merging | ✅ | - | - | ✅¹ | ✅ |
| Speculative merge queue | ✅ | - | - | - | - |

<sub>¹ Via Mergiraf integration.</sub>

## Benchmarks

| | Create 4 workspaces | vs. vepo | Disk (`du`) | Merge conflicts | Avg merge | Warm deps |
|---|---:|---:|---:|:-:|---:|:-:|
| **vepo** | **49 ms** | **1.0×** | **56 KiB** | **0 / 3** | **12 ms** | ✅ |
| `git worktree` | 182 ms | 3.7× | 720 KiB¹ | 2 / 3 | 28 ms | - |
| CoW clone (`cp -c`) | 3.16 s | 64× | 33.1 MiB² | 2 / 3 | 68 ms | ✅ |
| Full copy (`cp -R`) | 5.65 s | 114× | 33.1 MiB | 2 / 3 | 38 ms | ✅ |

<sub>4 workspaces · 2,000-file `node_modules` (8.3 MiB base repo) · ¹ excludes `node_modules` · ² logical size (APFS shared blocks) · [methodology](docs/COMPARISON.md) · [reproduce](scripts/compare.py)</sub>

**Everyday single-repo operations** (3,000-file TypeScript monorepo):

| Operation | Measured | Notes |
|---|---:|---|
| Warm isolated run (`vepo run`) | **40 ms** | `19.7 ms` leased `--no-capture`, deps stay warm |
| Code search (`vepo grep`) | **8.0 ms** | `0.27 ms` over persistent MCP (`VTR6` Bloom trigram index, `--def` symbol jump) |
| Symbol & range reads (`vepo read`) | **0.02–0.04 ms** | Persistent `VSYM1` symbol/outline index (`--symbol`, `--outline`, `--lines`) |
| Large artifact write | **13.7 ms** / **20.8 ms** | 10 MB JSON (~730 MB/s), 50 MB binary (~2.4 GB/s via `clonefile`) |
| Storage & reclamation | **1.19 MB** | 100 deltas / 500 edits, `100%` unreferenced CAS reclaimed by `vepo gc` |

<sub>Apple M4, macOS 15.8, vepo v0.1.0 · [all 33 performance gates](docs/PERFORMANCE_TARGETS.md) · [reproduce](scripts/perf_gate.py)</sub>

## Example

**Everyday isolated loop:** run an agent and test suite against a virtual view without touching your working tree, then inspect the semantic diff and land it:

```console
$ vepo new fix-auth
$ vepo run fix-auth -- codex "fix token expiry in src/auth.ts"
$ vepo run fix-auth --readonly tests/ -- pnpm test   # kernel-enforced read-only tests/
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth                                  # apply cleanly to HEAD
```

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

**Integrate with existing CLI, TUI, and GUI coding agents:**

```bash
vepo setup all                                        # Codex CLI shim + hooks, Claude Code hooks, Git AST merge-driver
vepo setup cursor                                     # Also supports: codex-app, t3code, windsurf, zed, vscode, opencode, gemini
```

**Give any agent an instant, dependency-warm workspace without touching your checkout (`vepo slot`):**

```bash
SLOT=$(vepo slot create feat-a)
codex -C "$SLOT" "Implement feature A"
vepo diff feat-a --tool delta                         # inspect with your preferred difftool
vepo slot remove feat-a
```

**Or drive deltas directly:**

```bash
vepo init --detect                                    # detect .env, workspaces, and services into vepo.toml
vepo new feat-a
vepo run feat-a --readonly tests/ -- pnpm test        # kernel-enforced read-only tests/
vepo try feat-a -- pnpm dev                           # live-synced local preview
vepo queue --land --delete feat-a feat-b -- pnpm test # verify and land one or many deltas
vepo mcp                                              # expose all tools over MCP (stdio)
```

Run `vepo --help` for core commands, or `vepo help-all` for Direct Mode (`read`, `grep`, `symbols`, `edit`), leases, history, and `op log`.

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md): Delta DAG, three-tier lifter, composition algebra, and projectors
- [docs/COMPARISON.md](docs/COMPARISON.md): Full ecosystem comparison and benchmark methodology
- [docs/PERFORMANCE_TARGETS.md](docs/PERFORMANCE_TARGETS.md): All 33 performance, large-artifact, and disk targets
- [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md): Harness integrations
- [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md): Hooks, MCP, and `vepo merge-driver`
- [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md): macOS 15.4+ FSKit and Linux FUSE VFS architecture

## License

[GPL-3.0](LICENSE)
