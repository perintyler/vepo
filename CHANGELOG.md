# Changelog

All notable changes to `vepo` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (pre-1.0).

## [0.1.0] - 2026-12-12

Initial public release of `vepo`, a local merge queue for parallel coding agents.

### Added

- **Semantic Delta store (`vepo-core`, `vepo-lift`):**
  - Content-addressed Delta DAG layered over any existing Git repository without touching the host checkout until landing.
  - Three-tier semantic lifter with a byte-exact round-trip safety guarantee (`crates/vepo-lift/src/lib.rs`): Tree-sitter CST ops (TypeScript/JavaScript, Vue SFC, Rust, Python, Go, Ruby, Swift), structured JSON/TOML/`.ipynb`/2-level YAML (`pnpm-lock.yaml` up to 32 MiB), anchored line hunks, and content-addressed blob fallback.
  - Order-symmetric algebraic Delta composition (`vepo compose`) and local speculative merge queue (`vepo queue --land`) with failing-candidate isolation and final-tree verification.
- **Reusable dependency-warm Slots (`vepo-project`):**
  - APFS `clonefile(2)` warm skeleton projector on macOS and Linux `overlayfs` support for `vepo run` (with skeleton fallback for `vepo slot`).
  - Optional `--readonly` path protection using Seatbelt on macOS and mount namespaces on Linux, plus `--writable-deps` / `writable_deps = true` for private copy-on-write dependency trees.
  - Explicit macOS 15.4+ FSKit backend (`--backend fskit`) and live bidirectional mounts (`vepo mount`).
- **Direct Mode & Fast Indexing (`vepo-direct`, `vepo-mcp`):**
  - Mmap trigram and symbol/outline indexes for sub-millisecond MCP reads, code search (`vepo grep`), and symbol lookups (`vepo read --symbol` / `--outline`).
  - Built-in MCP server (`vepo mcp`) with automatic slot discovery via `.vepo-slot-meta`.
- **Agent & IDE Integrations (`vepo-cli`):**
  - Tier 1 full slot integration for Codex (`vepo setup codex --global`) and Claude Code (`vepo setup claude`).
  - Tier 2 MCP and hydrate hooks for Cursor, Windsurf, Zed, VS Code, OpenCode, and Gemini CLI (`vepo setup <tool>`), plus optional ripgrep shim (`vepo setup rg`), Git merge driver (`vepo setup merge-driver`), and diagnostics (`vepo doctor`).
- **Benchmarks & Verification:**
  - Reproducible benchmark runner (`scripts/reproduce.sh`) covering 5-language historical OSS merge replay (`scripts/merge_replay_bench.py`), 16-candidate multi-agent workload (`scripts/agent_workload_bench.py`), and 33-target performance gate (`scripts/perf_gate.py --scale-profile monorepo-real`).
  - Release verification evidence (`docs/RELEASE_EVIDENCE.md`) across Linux and macOS CI.
