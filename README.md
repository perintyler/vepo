# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Run many coding agents against one repository. Keep their changes independent, reuse execution environments, and verify combinations before landing.**

Save edits as kilobyte-sized semantic **Deltas**. Open a dependency-warm **Slot** to run tools without touching your host working tree or duplicating `node_modules`. Compose Deltas algebraically across AST declarations and structured files, verify combinations with `vepo queue`, and land only what passes.

## Quick start

```console
$ vepo init
$ vepo new fix-auth
$ vepo run fix-auth -- codex "fix token expiry in src/auth.ts"
$ vepo run fix-auth --readonly tests/ -- pnpm test
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth
```

When multiple agents edit the same file (`math.py`), plain `git merge` conflicts. `vepo` composes per declaration, verifies the combined tree, and lands it:

```console
$ vepo compose agent-a agent-b --as both
Composed -> ff1a1d3a0750 (4 ops, 0 conflicts)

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

## Agent and IDE setup

Opt in per repository, then wire your agent harness in one command:

```bash
vepo init                                             # opt in per repository (or `vepo init --detect`)
vepo setup codex --global                             # Codex CLI shim + hooks + lazy read-only MCP
vepo setup claude                                     # Claude Code WorktreeCreate / WorktreeRemove hooks + MCP
vepo setup rg                                         # optional ripgrep fast-path shim (auto-discovers slots)
vepo setup cursor                                     # also: all, codex-app, t3code, windsurf, zed, vscode, opencode, gemini, merge-driver
vepo doctor                                           # verify shims, repo opt-in, active slots, indexes, and backend readiness
```

Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta` with no extra environment variables, and global `vepo mcp` never creates `.vepo/` in non-opted-in repos. To bypass the Codex shim for a single command, pass `-C <dir>` or set `VEPO_NO_SHIM=1`.

**Use `vepo slot` directly with any agent or orchestrator:**

```bash
SLOT=$(vepo slot create feat-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove feat-a && vepo diff feat-a --tool delta
```

**Or pin a live bidirectional mount for Cursor / VS Code / Zed:**

```bash
vepo mount feat-a --daemon                            # opens a live workspace in `.vepo/mounts/feat-a`
vepo mount feat-a --switch feat-b                     # switch Deltas in-place without reopening your IDE
vepo unmount feat-a
```

Run `vepo --help` for core commands, or `vepo help-all` for Direct Mode (`read`, `grep`, `symbols`, `edit`), leases, history, and `op log`.

## How it works

Most tools tie every change to its own working directory. `vepo` separates **change representation** from **execution**:

```text
         Immutable Git base
                 |
      +----------+----------+
      |          |          |
   Delta A    Delta B    Delta C     (kilobytes; no checkout required)
      |          |          |
      +----------+----------+
                 |
         Compose / select            (AST + JSON/YAML/TOML + CST fallback)
                 |
        Available warm Slot          (APFS clonefile on macOS / overlayfs on Linux)
                 |
        Execute and verify           (vepo run / vepo queue)
                 |
          Capture or land
```

- **Deltas:** Content-addressed DAG of semantic operations (Tree-sitter CST across TS/JS, Vue SFC, Rust, Python, Go, Ruby, Swift; JSON, TOML, `.ipynb`, and 2-level YAML / `pnpm-lock.yaml` up to 32 MiB; anchored text and blob fallback).
- **Slots:** On-demand execution environments (`project(base, Δ...)`) that keep dependencies warm, capture source writes back into the Delta, and cache build artifacts per Delta.
- **Platform notes:** `--readonly` uses mount namespaces on Linux and Seatbelt on macOS (nested Seatbelt may warn and continue without inner policy). `vepo run --backend auto` selects Linux OverlayFS or macOS warm skeleton; macOS FSKit is explicit (`--backend fskit`), and Linux FUSE is a target ([docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md)). For mutable dependency installs inside slots, pass `--writable-deps` or set `writable_deps = true` in `vepo.toml`. Autosave is best effort; checkpoint before ending a session.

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

**Multi-agent workload (16 candidates sharing 4 warm slots, 500 `node_modules` files, final-tree verified):**

| Backend | Wall-clock time | Verified landed (of 14 valid) | Failing auto-filtered | Merge conflicts | Total disk (incl. warm cache) |
|---|---:|---:|---:|---:|---:|
| **vepo** (`queue --land`) | **1.03 s** | **14 / 14** | 2 / 2 | **0** | **1.1 MB** |
| Pooled `git worktree` | 2.74 s | 10 / 14 | 2 / 2 | 4 | 8.3 MB |

**Everyday single-repo operations** (Apple M4, macOS 15.8.3, commit `468287f`, 3,000-file TypeScript monorepo):

| Operation | Measured (`468287f`) | Notes |
|---|---:|---|
| 4-agent warm slot wave (`vepo slot create`) | **54.0 ms** | `81.5 ms` cold 3k slot; `78.5 ms` dirty polyglot monorepo cold slot (`monorepo-real`) |
| Warm isolated run (`vepo run`) | **35.6 ms** | `14.3 ms` leased `--no-capture`, `27.2 ms` leased with capture |
| Code search (`vepo grep`) | **8.6 ms** | `0.39 ms` over persistent MCP (`VTR7` mmap trigram index; `--def` symbol jump) |
| Symbol & range reads (`vepo read`) | **0.05-0.08 ms** | `VSYM2` mmap symbol/outline index (`--symbol`, `--outline`, `--lines`) |
| Large artifact write | **15.7 ms** / **18.6 ms** | 10 MB JSON, 50 MB binary via `clonefile` |
| Storage & reclamation | **1.19 MB** | 100 deltas / 500 edits, `100%` unreferenced CAS reclaimed by `vepo gc` |
| Merge quality (`scripts/merge_replay_bench.py`) | **14 / 14** controlled · **155 / 186** 5-lang OSS | `55 / 55` `psf/requests` (`54 / 55` Git), `16 / 16` `cobra`, `24 / 31` `serde` (`0` reg), `100%` A+B/B+A symmetry |

<sub>Reproduce: [scripts/agent_workload_bench.py](scripts/agent_workload_bench.py) · [scripts/perf_gate.py](scripts/perf_gate.py) · [scripts/merge_replay_bench.py](scripts/merge_replay_bench.py) · [scripts/compare.py](scripts/compare.py) · [scripts/oss_workflow_qa.py](scripts/oss_workflow_qa.py) (`ripgrep`, `zod`, `fastapi`, `vuejs/core`) · [all 33 performance targets](docs/PERFORMANCE_TARGETS.md) · [release verification evidence](docs/RELEASE_EVIDENCE.md)</sub>

## Documentation

| Guide | Covers |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Delta DAG, three-tier lifter, composition algebra, and projectors |
| [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md) | Agent harness integrations (`vepo setup` + `vepo slot`) |
| [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) | MCP server, hooks, and `vepo merge-driver` |
| [docs/COMPARISON.md](docs/COMPARISON.md) | Full ecosystem comparison and benchmark methodology |
| [docs/PERFORMANCE_TARGETS.md](docs/PERFORMANCE_TARGETS.md) | All 33 performance, large-artifact, and disk targets |
| [docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md) | Verified CI runs, runner/backend matrix, and OS enforcement scope |
| [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) | macOS 15.4+ FSKit and Linux FUSE VFS architecture |
| [docs/V2_ROADMAP.md](docs/V2_ROADMAP.md) | v2 roadmap, monorepo targets, and workflow integration plan |

## License

[GPL-3.0](LICENSE)
