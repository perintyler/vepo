# `vepo`

**Composable Semantic Deltas + Ephemeral Virtual Checkouts for Coding Agents.**

`vepo` separates **Change Representation (Deltas)** from **Execution Projection (Virtual Checkouts)**—so coding agents can author, search, fork, rewind, and compose changes in O(1) without checking out worktrees, and materialize native-speed isolated POSIX checkouts on demand when compilers, test runners, or servers need a directory.

See [GOAL.md](GOAL.md), [ARCHITECTURE.md](ARCHITECTURE.md), the [ecosystem comparison & head-to-head benchmark](docs/COMPARISON.md) (`python3 scripts/compare.py`), and the empirical benchmarks in [`research/`](research/).

---

## Install / Build

```bash
cargo build --release
# Binary at: ./target/release/vepo
```

---

## Quickstart

```bash
# 1. Initialize vepo inside any Git repo
vepo init

# 2. Create two parallel agent Deltas (O(1), zero disk checkout)
vepo new agent-a --author claude-1
vepo new agent-b --author claude-2

# 3. Direct Mode (0-checkout read, grep, symbols, edit)
vepo symbols agent-a src/lib.ts
vepo grep agent-a "mergeBounds"
vepo edit agent-a src/lib.ts --replace "return a + b;" --with "return a + b + 1;" -m "update mergeBounds"
vepo status

# 4. Run commands in an ephemeral isolated Virtual Checkout (with Split-Plane Write-Back)
#    Source writes are auto-lifted via Tree-sitter into the Delta; build artifacts are ignored.
vepo run agent-a -- pnpm test
vepo run agent-a --readonly tests/ -- ./run-fix.sh   # Anti-cheat: tests/ is kernel read-only!

# 5. Algebraically compose N parallel Deltas (commutative Tier-1 ops, first-class Conflicts)
vepo compose agent-a agent-b --as combined
vepo diff combined
vepo conflicts combined

# 6. Speculative Multi-Agent Verifier (compose + mount + test without touching disk)
vepo verify agent-a agent-b -- pnpm test

# 7. Land directly onto your current branch (or export to a separate branch without touching your working tree)
vepo land combined --message "Merge agent-a and agent-b" --delete
# Or export without touching your working tree:
# vepo export combined --branch vepo/combined --message "Merge agent-a and agent-b"
# Clean up unused Deltas with: vepo drop <delta>

# 8. Start the built-in MCP server for coding agents
vepo mcp
```

---

## Backends (`--backend`)

- `auto` — `linux-overlay` on Linux, `mac-skeleton` on macOS.
- `mac-skeleton` — Parallel Rust `clonefile(2)` Warm Skeleton + shallow `node_modules` (`.pnpm` → 1 symlink) + macOS Seatbelt (`sandbox-exec`) write-guard. ~2 ms delta swap.
- `linux-overlay` — Kernel `overlayfs` + private mount namespace (`unshare -m`, optional `--net-isolate`). ~3 ms O(1) cold mount at the exact canonical repo path.
- `mac-vm` — VirtioFS + in-guest Linux kernel `overlayfs` via Lima (`--vm <name>`) for full canonical path invariance (Python `.venv`, CMake) on macOS.
