# `vepo`

**Composable Semantic Deltas + Ephemeral Virtual Checkouts for Coding Agents.**

`vepo` separates **Change Representation (Deltas)** from **Execution Projection (Virtual Checkouts)**—so coding agents can author, search, fork, rewind, and compose changes in O(1) without checking out Git worktrees, and materialize native-speed isolated POSIX checkouts on demand when compilers, test runners, or dev servers need a directory.

---

## Install

```bash
cargo build --release
mkdir -p ~/.local/bin
ln -sf "$(pwd)/target/release/vepo" ~/.local/bin/vepo
```

Optional harness launchers:
```bash
ln -sf "$(pwd)/scripts/vepo-codex" ~/.local/bin/vepo-codex
ln -sf "$(pwd)/scripts/vepo-wt"    ~/.local/bin/vepo-wt
```

---

## Quickstart

### 1. Warm Slots for Coding Agents (Codex, Claude Code, Worktrunk)
Give any coding agent an isolated, dependency-warm directory (`node_modules`, Cargo/Python/Go caches, per-slot service ports) with native file/shell tool speed—then compose parallel agents semantically:

```bash
# OpenAI Codex CLI (interactive or headless `codex exec`)
vepo-codex feat-auth -- "Add JWT refresh token rotation"

# Or use the harness-agnostic `vepo slot` primitive directly:
SLOT=$(vepo slot create agent-a)
codex -C "$SLOT" "Implement feature A"
vepo slot remove agent-a
```

See the dedicated integration guides:
- **[OpenAI Codex CLI](docs/CODEX.md)** (`vepo slot`, `scripts/vepo-codex`, `.codex/hooks.json`)
- **[Claude Code](docs/CLAUDE_CODE.md)** (`WorktreeCreate` / `WorktreeRemove` hook backend)
- **[Worktrunk (`wt`) & Git / `jj` Merge Driver](docs/WORKTRUNK.md)** (`vepo-wt` + `vepo merge-driver`)

### 2. Core Delta Workflow (Zero-Checkout Authoring, Composition, Verification & Landing)

```bash
# Initialize inside any Git repository
vepo init

# Create two parallel Deltas (O(1), zero disk checkout; supports --base <ref|sha>)
vepo new agent-a --author codex-1
vepo new agent-b --author codex-2

# Run commands in an isolated ephemeral Virtual Checkout (Split-Plane Write-Back)
vepo run agent-a -- pnpm test
vepo run agent-a --readonly tests/ -- ./run-fix.sh   # Anti-cheat: tests/ is kernel read-only

# Algebraically compose N parallel Deltas (commutative Tier-1 AST/JSON/TOML ops + N-way diff3)
vepo compose agent-a agent-b --as combined
vepo diff combined
vepo conflicts combined

# Speculatively verify & land cleanly onto your branch (or export without touching your working tree)
vepo queue --land --delete agent-a agent-b -- pnpm test
# Or export to a PR branch without touching your working tree:
# vepo export combined --branch feat/combined --append --push

# One-command human handoff preview with live edit sync
vepo try combined -- pnpm dev

# Built-in MCP server over stdio
vepo mcp
```

Run `vepo --help` for the curated core commands, or `vepo help-all` for the full command list (including Direct Mode `read`/`grep`/`symbols`/`edit`, mounts, leases, history, and `op log`).

---

## Execution Backends (`--backend`)

- `auto` — `linux-overlay` on Linux, `mac-skeleton` on macOS.
- `mac-skeleton` — Parallel Rust APFS `clonefile(2)` Warm Skeleton + shallow `node_modules` projection + macOS Seatbelt (`sandbox-exec`) write-guard.
- `linux-overlay` — Kernel `overlayfs` + private mount namespace (`unshare -m`, optional `--net-isolate`).
- `mac-vm` — Explicit VirtioFS + in-guest Linux kernel `overlayfs` via Lima (`--backend mac-vm --vm <name>`).

---

## Documentation

| Document | Contents |
|---|---|
| [GOAL.md](GOAL.md) | Core thesis and problem statement |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Delta DAG, 3-tier lifter, algebra, and projector architecture |
| [docs/COMPARISON.md](docs/COMPARISON.md) | Ecosystem comparison matrix & repeatable benchmarks (`python3 scripts/compare.py`) |
| [docs/CODEX.md](docs/CODEX.md) | OpenAI Codex CLI warm slots & live `.codex/hooks.json` checkpointing |
| [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) | Claude Code `WorktreeCreate` / `WorktreeRemove` hook integration |
| [docs/WORKTRUNK.md](docs/WORKTRUNK.md) | Worktrunk (`wt`) shim & Git / `jj` `vepo merge-driver` setup |
| [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) | General agent hook & MCP integration patterns |
| [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) | Long-term macOS 15.4+ FSKit / Linux FUSE VFS design |
| [research/](research/) | Empirical benchmarks & design notes |
