# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**vepo is a local merge queue for parallel coding agents: each agent's changes are stored as semantic deltas over one Git base, run in reusable dependency-warm slots, and tested together before landing.**

## Core loop

Opt in once with `vepo init`, then work through five commands: `vepo new`, `vepo run`, `vepo diff`, `vepo queue --land`, and `vepo land`.

```console
$ vepo init
$ vepo new fix-auth
$ vepo run fix-auth -- codex "fix token expiry in src/auth.ts"
$ vepo run fix-auth --readonly tests/ -- pnpm test
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth
```

When multiple agents edit the same file (`math.py`), plain `git merge` conflicts. `vepo` composes per declaration, tests the combined tree in a warm slot, filters out failing candidates, and lands only what passes:

```console
$ vepo queue --land agent-a agent-b -- pytest
Queue summary (pinned 9e0fdefbb615): accepted=[agent-a, agent-b] solo_failed=[] incompatible=0
Landed verified tree -> HEAD (c5cc3f7ac631)
```

For live IDE mounts (`vepo mount`), Direct Mode (`read`, `grep`, `symbols`, `edit`), and explicit slot leases (`vepo slot`), run `vepo help-all` or see the guides under [`docs/`](docs/AGENT_HOOKS.md).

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
         Compose / select            (AST + JSON/YAML/TOML + hunk/blob fallback)
                 |
        Available warm Slot          (APFS clonefile on macOS / overlayfs on Linux)
                 |
        Execute and verify           (vepo run / vepo queue)
                 |
          Capture or land
```

- **Deltas:** Content-addressed DAG of semantic operations (Tree-sitter CST across TS/JS, Vue SFC, Rust, Python, Go, Ruby, Swift; JSON, TOML, `.ipynb`, and 2-level YAML / `pnpm-lock.yaml` up to 32 MiB; anchored line hunks and content-addressed blobs).
- **Byte-exact round-trip safety guarantee:** Before accepting any structured lift (AST, JSON, YAML, or TOML), [`crates/vepo-lift/src/lib.rs`](crates/vepo-lift/src/lib.rs) projects the lifted ops back onto the base file and verifies that the output matches the edited file byte-for-byte. If a structured lift cannot reproduce the edit verbatim (or hits unsupported syntax), `vepo` automatically falls back to anchored line hunks and then to a whole-file content-addressed blob. Lifting can never silently corrupt a file.
- **Slots:** On-demand execution environments (`project(base, Delta...)`) that keep dependencies warm, capture source writes back into the Delta, and cache build artifacts per Delta.

## When to use what

Different tools solve different problems. Pick the one that matches your workflow:

| Workload | Recommended tool | Why |
|---|---|---|
| Solo work or 1-3 long-lived feature branches | `git worktree` or [Worktrunk](docs/WORKTRUNK.md) | Zero new concepts, full native Git compatibility, and Worktrunk handles worktree lifecycle cleanly. |
| Interactive history rewriting, stacked commits, and rebase ergonomics | `jj` (Jujutsu) | First-class conflict-as-data history model and effortless commit splitting/squashing. |
| Drop-in syntax-aware Git merge driver only | `Mergiraf` | Standalone, mature AST merge driver without changing how you manage checkouts or test runs. |
| Dozens of speculative agent candidates sharing a small warm slot pool + local `queue --land` | **vepo** | Decouples kilobyte-sized semantic Deltas from warm execution slots, composes edits algebraically, and verifies combinations locally before touching `HEAD`. |

## Benchmarks

### 1. Five-language historical merge replay (real OSS commits)

Replayed two-parent merge commits from five open-source repositories ([`scripts/merge_replay_bench.py`](scripts/merge_replay_bench.py)), checking exact match against the historical merge commit, regressions vs. plain Git, and order symmetry (`compose(A, B) == compose(B, A)`):

| Corpus | Language | Cases | **vepo** exact | `git merge-file` exact | Order mismatches |
|---|---|---:|---:|---:|---:|
| `psf/requests` | Python | 55 | **55 / 55** | 54 / 55 | 0 |
| `spf13/cobra` | Go | 16 | **16 / 16** | 16 / 16 | 0 |
| `serde-rs/serde` | Rust | 31 | **24 / 31** | 24 / 31 | 0 |
| `mermaid-js/mermaid` | TypeScript | 49 | **42 / 49** | 42 / 49 | 0 |
| `expressjs/express` | JavaScript | 35 | **18 / 35** | 18 / 35 | 0 |
| **Total (5-lang OSS)** | | **186** | **155 / 186** | **154 / 186** | **0** |
| Controlled same-file matrix | Multi-lang | 14 compatible (+2 conflicts) | **14 / 14** | 2 / 14 | 0 |

### 2. Warm slot reuse and everyday operations

Measured on Apple M4, macOS 15.8.3, commit `468287f`, 3,000-file TypeScript monorepo ([`scripts/perf_gate.py`](scripts/perf_gate.py)):

| Operation | Measured (`468287f`) | Notes |
|---|---:|---|
| 4-agent warm slot wave (`vepo slot create`) | **54.0 ms** | `81.5 ms` cold 3k slot; `78.5 ms` dirty polyglot monorepo cold slot (`monorepo-real`) |
| Warm isolated run (`vepo run`) | **35.6 ms** | `14.3 ms` leased `--no-capture`; `27.2 ms` leased with capture |
| Code search (`vepo grep`) | **8.6 ms** | `0.39 ms` over persistent MCP (mmap trigram index; `--def` symbol jump) |
| Symbol and range reads (`vepo read`) | **0.05-0.08 ms** | mmap symbol/outline index (`--symbol`, `--outline`, `--lines`) |
| Large artifact write | **15.7 ms** / **18.6 ms** | 10 MB JSON, 50 MB binary via `clonefile` |
| Storage and reclamation | **1.19 MB** | 100 deltas / 500 edits; `100%` unreferenced CAS reclaimed by `vepo gc` |

### 3. Multi-agent workload (16 candidates sharing 4 warm slots)

End-to-end synthetic workload ([`scripts/agent_workload_bench.py`](scripts/agent_workload_bench.py)): 16 concurrent candidates (14 valid, 2 deliberately failing) sharing 4 reusable slots with 500 `node_modules` files and final-tree verification. Note that this script tests synthetic same-file scenarios (adjacent functions, shared imports, `package.json` scripts, `config.toml` keys) to stress-test concurrent integration:

| Backend | Wall-clock time | Verified landed (of 14 valid) | Failing auto-filtered | Merge conflicts | Total disk (incl. warm cache) |
|---|---:|---:|---:|---:|---:|
| **vepo** (`queue --land`) | **1.03 s** | **14 / 14** | 2 / 2 | **0** | **1.1 MB** |
| Pooled `git worktree` | 2.74 s | 10 / 14 | 2 / 2 | 4 | 8.3 MB |

Reproduce all three benchmark suites locally and write a timestamped JSON report with [`scripts/reproduce.sh`](scripts/reproduce.sh):

```bash
./scripts/reproduce.sh
```

See [all 33 performance targets](docs/PERFORMANCE_TARGETS.md) and [release verification evidence](docs/RELEASE_EVIDENCE.md) for full methodology and CI run links.

## Agent and IDE setup

Opt in per repository with `vepo init`, then wire your harness by integration tier:

- **Tier 1 (Full Slot integration + hooks + MCP):**
  - **Codex:** `vepo setup codex --global` (Codex CLI shim, hooks, and lazy read-only MCP; see [docs/CODEX.md](docs/CODEX.md))
  - **Claude Code:** `vepo setup claude` (`WorktreeCreate` / `WorktreeRemove` hooks + MCP; see [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md))
- **Tier 2 (MCP + hydrate hooks):**
  - **Cursor, Windsurf, Zed, VS Code, OpenCode, Gemini CLI:** `vepo setup <tool>` (e.g. `vepo setup cursor`; also `vepo setup rg` for the optional ripgrep fast-path shim and `vepo setup merge-driver`; see [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md))

Run `vepo doctor` to verify shims, repo opt-in, active slots, indexes, and backend readiness. Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta`, and global `vepo mcp` never creates `.vepo/` in non-opted-in repos.

## Why shouldn't I use vepo?

- **You only run 1-2 long-lived branches at a time:** `git worktree` or Worktrunk is simpler and has zero extra machinery.
- **You need Windows support:** Only macOS (APFS) and Linux are supported today.
- **You need hard VM isolation for untrusted code:** `vepo` provides directory separation and optional OS-level `--readonly` enforcement (Seatbelt on macOS, mount namespaces on Linux), not a VM or container boundary.
- **You rely on zero-copy `vepo slot` on Linux:** `vepo run` uses Linux `overlayfs` when mount namespaces are available, but `vepo slot` and leased slots currently use the skeleton projector, which copies files on Linux instead of zero-copy cloning.

## Status

`vepo` is **pre-1.0** (`v0.1.0`). Core workflows, Delta storage, and the merge queue are tested on macOS and Linux CI ([docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md)), while CLI flags and internal formats may still evolve before `1.0`.

| Platform | `vepo run` (`--backend auto`) | `vepo slot` / leases | Notes |
|---|---|---|---|
| **macOS (APFS)** | Warm skeleton (`clonefile(2)`) | Warm skeleton (`clonefile(2)`) | Explicit `--backend fskit` available on macOS 15.4+ with a signed FSKit extension ([docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md)). |
| **Linux** | `overlayfs` (mount namespace; skeleton fallback) | Skeleton projector (file copy) | Linux FUSE is a target architecture, not implemented yet. |
| **Windows** | Unsupported | Unsupported | Not planned for initial releases. |

**Sandbox and dependency scope:** `vepo run --readonly <path>` enforces read-only paths via Seatbelt on macOS (nested Seatbelt may warn and continue without an inner policy) and mount namespaces on Linux. Raw `vepo slot` checkouts run external agents directly without Seatbelt. To give each slot a private copy-on-write `node_modules` for mutable installs, pass `--writable-deps` or set `writable_deps = true` in `vepo.toml`.

## FAQ

**Does `vepo` replace `git` or `jj`?**
No. `vepo` layers on top of any existing Git repository without altering Git history until you run `vepo land` or `vepo queue --land`, which write ordinary Git commits and branches.

**Is `vepo` a security sandbox?**
No. It isolates working directories so parallel agents do not clobber each other or your host checkout, with best-effort OS `--readonly` protection during `vepo run`. Do not treat it as a VM boundary for untrusted code.

**What happens when AST lifting fails or sees unsupported syntax?**
Every structured lift must pass a byte-exact round-trip check against the edited file ([`crates/vepo-lift/src/lib.rs`](crates/vepo-lift/src/lib.rs)). If it fails or encounters unsupported syntax, `vepo` falls back cleanly to anchored line hunks and then to a content-addressed blob, so files are never silently corrupted.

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
| [CHANGELOG.md](CHANGELOG.md) | Release history and notable changes |

## License

[GPL-3.0](LICENSE)
