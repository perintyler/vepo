# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Instant, dependency-warm workspaces and AST-level merging for parallel coding agents.**

Run multiple agents on the same Git repo without slow worktrees, cold `node_modules` installs, or false line-based merge conflicts.

## How it compares

| | **vepo** | `git worktree` | Worktrunk | jj | Mergiraf |
|---|:-:|:-:|:-:|:-:|:-:|
| Isolated workspace per agent | ✅ | ✅ | ✅ | ✅ | — |
| Dependencies already warm | ✅ | — | ✅ | — | — |
| Edit without a checkout | ✅ | — | — | — | — |
| Code-aware merging | ✅ | — | — | ✅¹ | ✅ |
| Speculative merge queue | ✅ | — | — | — | — |

<sub>¹ Via Mergiraf integration.</sub>

## Benchmarks

| | Create 4 workspaces | vs. vepo | Merge conflicts | Avg merge | Warm deps |
|---|---:|---:|:-:|---:|:-:|
| **vepo** | **0.12 s** | **1.0×** | **0 / 3** | **22 ms** | ✅ |
| `git worktree` | 2.08 s | 17× | 2 / 3 | 101 ms | — |
| CoW clone (`cp -c`) | 6.86 s | 58× | 2 / 3 | 55 ms | ✅ |
| Full copy (`cp -R`) | 9.15 s | 77× | 2 / 3 | 77 ms | ✅ |

<sub>4 parallel agents · 2,000-file `node_modules` · Apple M4, macOS 15.0, vepo v0.1.0 · [methodology & disk footprint](docs/COMPARISON.md) · [reproduce](scripts/compare.py)</sub>

## Example

Two agents edit the same file (`math.py`). Plain `git merge` conflicts; `vepo` composes per declaration, verifies the combined tree, and lands it:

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

Or build from source to also link the optional Codex / Worktrunk launchers (`scripts/vepo-codex`, `scripts/vepo-wt`):

```bash
git clone https://github.com/perintyler/vepo && cd vepo
cargo build --release
ln -sf "$(pwd)/target/release/vepo" ~/.local/bin/vepo
```

## Usage

**Zero-workflow-change setup for CLI, TUI, and GUI coding agents:**

```bash
vepo setup all                                        # Codex CLI shim + hooks, Claude Code hooks, Git AST merge-driver
vepo setup cursor                                     # Also supports: codex-app, t3code, windsurf, zed, vscode, opencode, gemini
```

**Or create an isolated, warm workspace for any agent (`vepo slot`):**

```bash
SLOT=$(vepo slot create agent-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove agent-a
```

**Or drive deltas directly:**

```bash
vepo init
vepo new agent-a && vepo new agent-b
vepo run agent-a --readonly tests/ -- pnpm test       # kernel-enforced read-only tests/
vepo try agent-a -- pnpm dev                          # live-synced local preview
vepo queue --land --delete agent-a agent-b -- pnpm test
vepo mcp                                              # expose all tools over MCP (stdio)
```

Run `vepo --help` for core commands, or `vepo help-all` for Direct Mode (`read`/`grep`/`symbols`/`edit`), leases, history, and `op log`.

## Architecture & Scope

vepo separates **change representation** from **execution**:

- **Change representation** is a content-addressed DAG of semantic **Deltas** (Tree-sitter CST ops with anchored text/blob fallback). Deltas are kilobytes, compose algebraically across declarations/imports/JSON/TOML keys, and need no directory on disk.
- **Execution** is an on-demand **virtual checkout** (`project(base, Δ…)` via APFS `clonefile(2)` warm slots on macOS or `overlayfs` on Linux) that splits source writes back into the delta and keeps build artifacts cached per delta.

**Scope boundaries:** vepo protects workspace and test integrity (repo write-guard, `--readonly`, opt-in `--net-isolate`), not hostile code — use a VM or container (`--backend mac-vm`, Docker, E2B) for untrusted execution. On macOS, a repo's first cold slot scales with tracked file count; subsequent commits roll forward incrementally via `git diff`.

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — Delta DAG, three-tier lifter, composition algebra, and projectors
- [docs/COMPARISON.md](docs/COMPARISON.md) — Full ecosystem comparison and benchmark methodology
- [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md) — Harness integrations
- [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) — Hooks, MCP, and `vepo merge-driver`
- [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) — Future macOS 15.4+ FSKit / Linux FUSE VFS design

## License

[GPL-3.0](LICENSE)
