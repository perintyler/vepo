# vepo

**Composable semantic deltas + ephemeral virtual checkouts for coding agents.**

vepo separates *what changed* from *where code runs*:

- **Deltas** are small, code-aware records of changes. Edits are parsed with Tree-sitter into operations on functions, imports, and JSON/TOML keys. A delta takes kilobytes, can be created, forked, and rewound in O(1), and can be read, searched, edited, and composed with no checkout on disk.
- **Virtual checkouts** are isolated, dependency-warm POSIX directories that vepo builds on demand when a compiler, test runner, or dev server needs real files. It uses APFS clones on macOS and `overlayfs` on Linux, so a checkout is ready in milliseconds and is thrown away afterwards.

The result: many coding agents can work on one repo at the same time without stepping on each other. Their work is then merged function by function instead of line by line, tested as one combined tree, and landed as ordinary Git commits.

```bash
vepo slot create agent-a                         # an isolated, warm checkout (no reinstall; ~5–18 ms per leased run)
vepo queue --land agent-a agent-b -- pnpm test   # compose both deltas, test the result, land it if green
```

---

## The problem

Coding agents like Claude Code and Codex can work for a long time without supervision, so it's natural to run several in parallel. In practice that goes wrong in two places:

1. **Giving each agent its own workspace is slow.** `git worktree` creates a full checkout per agent. Every one starts cold, so you reinstall `node_modules`, rebuild `target/`, and fight over the same dev-server ports.
2. **Combining their work is painful.** Git merges text line by line. If two agents touch the same file, even different functions in it, you get a conflict that you have to resolve by hand.

Existing tools solve one half or the other. Worktree managers and sandboxes isolate execution, but still treat code as opaque text. Semantic merge tools and next-generation VCSs understand changes, but still need a physical checkout to run anything. vepo does both.

## See it work

Two agents edit the same file. One documents `add` and adds `mul`. The other documents `sub` and adds `div`.

With plain Git:

```console
$ git merge agent-b
CONFLICT (content): Merge conflict in math.py
Automatic merge failed; fix conflicts and then commit the result.
```

With vepo:

```console
$ vepo compose agent-a agent-b --as both
Composed -> ff1a1d3a0750 (4 ops, 0 conflicts)

$ vepo diff both
  [T1] math.py :: decl:add#body
  [T1] math.py :: decl:div#body
  [T1] math.py :: decl:mul#body
  [T1] math.py :: decl:sub#body
 def add(a, b):
+    """Add two numbers."""
     return a + b

 def sub(a, b):
+    """Subtract b from a."""
     return a - b
+
+def mul(a, b):
+    return a * b
+
+def div(a, b):
+    return a / b

$ vepo queue --land agent-a agent-b -- pytest
Queue summary (pinned 9e0fdefbb615): accepted=[agent-a, agent-b] solo_failed=[] incompatible=0
Landed verified tree -> HEAD (c5cc3f7ac631)
```

Git sees overlapping lines. vepo sees four independent operations on four declarations (`[T1]` marks a structural, Tree-sitter-level operation), so they commute. Your working tree isn't touched until the verified tree lands.

## How it compares

| | `git worktree` | Worktrunk | jj | Mergiraf | **vepo** |
|---|:-:|:-:|:-:|:-:|:-:|
| Isolated workspace per agent | ✓ | ✓ | ✓ | – | ✓ |
| Dependencies already warm | – | ✓ | – | – | ✓ |
| Edit without a checkout | – | – | – | – | ✓ |
| Code-aware merging | – | – | via Mergiraf | ✓ | ✓ |
| Test the combined result before landing | – | – | – | – | ✓ |

### Measured head-to-head (`4` parallel agents, `2,000` `node_modules` files, Apple Silicon)

| Approach | Spawn All (4 agents) | Warm `node_modules` | Parallel Merge Conflicts (3 scenarios) | Avg Merge Time | Delta / Workspace Disk |
|---|---:|:---:|:---:|---:|---|
| **vepo** | **119 ms** | ✓ (shallow symlink) | **0 / 3** | **21.5 ms** | 56 KiB deltas (+ shared APFS slot cache) |
| `git worktree` | 2.08 s | ✗ (needs reinstall) | 2 / 3 | 101.0 ms | 720 KiB (no deps) |
| CoW clone (`cp -c`) | 6.86 s | ✓ (cloned) | 2 / 3 | 55.3 ms | 33.1 MiB logical (shared blocks) |
| Full copy (`cp -R`) | 9.15 s | ✓ (copied) | 2 / 3 | 77.0 ms | 33.1 MiB physical |

*Scenarios: adjacent JSDoc + body edits on the same function, two new functions appended to the same file, and two new `package.json` scripts. Reproduce locally with `python3 scripts/compare.py --agents 4 --dep-files 2000`. Full ecosystem matrix in [docs/COMPARISON.md](docs/COMPARISON.md).*

**Where vepo isn't the right tool:** it isn't a security sandbox for untrusted code. On macOS it blocks writes to your repo, but `$HOME` and the network stay reachable, so use a VM or container (E2B, Docker, `--backend mac-vm`) for that. On very large monorepos (50k+ files), the first, cold checkout on macOS still takes noticeable time to build.

## What you get

- **Instant, warm checkouts.** Each agent gets a real directory with `node_modules`, Cargo, Python, and Go caches already in place, plus its own ports. A warm checkout is ready in milliseconds, and repeated commands inside an active slot run in ~5–18 ms.
- **Semantic composition.** Deltas compose per function, per import, and per JSON/TOML key, with an N-way `diff3` fallback inside a declaration. Real conflicts are first-class objects you can inspect (`vepo conflicts`) and resolve (`vepo resolve`).
- **Zero-checkout editing.** `vepo read`, `grep`, `symbols`, and `edit` work directly on a delta. Agents that only need to read and edit never need a directory.
- **History per delta.** `vepo log`, `rewind`, `fork`, `split`, and `undo` operate on each delta independently. `vepo op log` records every operation.
- **Speculative verification.** `vepo queue` composes N deltas, runs your tests against that exact candidate tree pinned to `HEAD`, bisects to find incompatible deltas if anything fails, and lands only what passes.
- **Write-protected tests.** `vepo run --readonly tests/` makes paths read-only at the kernel level (Seatbelt on macOS, mount namespace on Linux), so an agent can't make tests pass by editing them.
- **Integrations.** Hooks for [Claude Code](docs/CLAUDE_CODE.md), [Codex](docs/CODEX.md), and [Worktrunk](docs/WORKTRUNK.md), a Git/jj merge driver (`vepo merge-driver`), and an MCP server (`vepo mcp`).
- **Git in, Git out.** Deltas are anchored to a Git commit and land with `vepo land`, or are exported to a branch with `vepo export`, without touching your working tree.

## Install

vepo runs on macOS and Linux and builds from source with Rust:

```bash
git clone https://github.com/perintyler/vepo && cd vepo
cargo build --release
mkdir -p ~/.local/bin
ln -sf "$(pwd)/target/release/vepo" ~/.local/bin/vepo
```

Optional harness launchers:

```bash
ln -sf "$(pwd)/scripts/vepo-codex" ~/.local/bin/vepo-codex
ln -sf "$(pwd)/scripts/vepo-wt"    ~/.local/bin/vepo-wt
```

## Quick start

### 1. Warm slots for coding agents

A slot is a named delta with a warm virtual checkout attached. `vepo slot create` prints the directory path, so any tool can use it:

```bash
SLOT=$(vepo slot create agent-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove agent-a

# Or with the Codex launcher:
vepo-codex feat-auth -- "Add JWT refresh token rotation"
```

| Harness | Setup |
|---|---|
| Claude Code | [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md): a `WorktreeCreate` / `WorktreeRemove` hook, so Claude's worktrees become vepo slots |
| OpenAI Codex | [docs/CODEX.md](docs/CODEX.md): `vepo slot`, `scripts/vepo-codex`, and `.codex/hooks.json` checkpointing |
| Worktrunk / Git / jj | [docs/WORKTRUNK.md](docs/WORKTRUNK.md): the `vepo-wt` shim and `vepo merge-driver` |

### 2. The core delta workflow

```bash
# Initialize inside any Git repository
vepo init

# Create two deltas: no checkout on disk (use --base <ref|sha> to anchor elsewhere)
vepo new agent-a --author codex-1
vepo new agent-b --author codex-2

# Run a command in an ephemeral virtual checkout. Source edits are written back
# into the delta, and build artifacts go to a per-delta cache.
vepo run agent-a -- pnpm test
vepo run agent-a --readonly tests/ -- ./run-fix.sh   # tests/ is read-only at the kernel level

# Compose deltas and inspect the result
vepo compose agent-a agent-b --as combined
vepo diff combined
vepo conflicts combined

# Preview the result yourself, with edits live-synced into a running dev server
vepo try combined -- pnpm dev

# Verify the composed tree and land it on your branch
vepo queue --land --delete agent-a agent-b -- pnpm test
# Or export to a PR branch without touching your working tree:
# vepo export combined --branch feat/combined --append --push

# Expose all of this to agents over MCP (stdio)
vepo mcp
```

Run `vepo --help` for the core commands, or `vepo help-all` for the full list, including Direct Mode (`read`/`grep`/`symbols`/`edit`), mounts, leases, history, and `op log`.

## How it works

- **Change representation.** Deltas live in a content-addressed store (BLAKE3 + zstd, SQLite WAL) as an append-only DAG with per-turn provenance. A three-tier lifter turns edits into structured operations: Tree-sitter CST operations where the language is supported, anchored text edits otherwise, and whole-file blob replacement as a last resort. Composition is algebraic, so operations on different declarations commute and real overlaps become first-class conflicts.
- **Execution projection.** A virtual checkout is `project(base, Δ…)`: your Git base plus one or more deltas, materialized as a real directory. Writes are split: source-file writes are lifted back into the delta, and build artifacts go to a per-delta cache, so outputs never pollute the change.
- **Git bridge.** Deltas are anchored to a Git commit, and exported or landed through Git plumbing, with no working-tree checkout involved.

More detail: [ARCHITECTURE.md](ARCHITECTURE.md) · [GOAL.md](GOAL.md)

## Execution backends (`--backend`)

- `auto`: `linux-overlay` on Linux, `mac-skeleton` on macOS.
- `mac-skeleton`: a parallel Rust APFS `clonefile(2)` warm skeleton, shallow `node_modules` projection, and a macOS Seatbelt (`sandbox-exec`) write-guard.
- `linux-overlay`: kernel `overlayfs` in a private mount namespace (`unshare -m`, optional `--net-isolate`).
- `mac-vm`: VirtioFS plus in-guest Linux `overlayfs` via Lima (`--backend mac-vm --vm <name>`).

## Documentation

| Document | Contents |
|---|---|
| [GOAL.md](GOAL.md) | Core thesis and problem statement |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Delta DAG, three-tier lifter, composition algebra, and projector architecture |
| [docs/COMPARISON.md](docs/COMPARISON.md) | Ecosystem comparison matrix and repeatable benchmarks |
| [docs/CODEX.md](docs/CODEX.md) | OpenAI Codex CLI warm slots and `.codex/hooks.json` checkpointing |
| [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) | Claude Code `WorktreeCreate` / `WorktreeRemove` hook integration |
| [docs/WORKTRUNK.md](docs/WORKTRUNK.md) | Worktrunk (`wt`) shim and Git / jj `vepo merge-driver` setup |
| [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) | General agent hook and MCP integration patterns |
| [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) | Long-term macOS 15.4+ FSKit / Linux FUSE VFS design |
| [research/](research/) | Empirical benchmarks and design notes |

## License

[GPL-3.0](LICENSE)
