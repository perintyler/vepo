# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

**Edit, combine and land changes to a Git repository without checking it out.**

Git ties every line of work to a working tree, so starting, switching, keeping open and merging lines of work all pay for a checkout. Editing code doesn't need one; only running it does. vepo records each line of work as a **Delta**: content-addressed edits against a Git commit, stored per declaration where Tree-sitter supports the language. You read, search, edit, compose and land Deltas directly, and vepo projects a Delta into a dependency-warm directory (a **Slot**) only when a compiler, test runner, server or coding agent needs one. The same commands serve a person, a script or an agent.

## Core loop

```console
$ vepo init
$ vepo new fix-auth                                   # a line of work; no directory is created
$ vepo grep fix-auth verifyToken
$ vepo edit fix-auth src/auth.ts --replace "exp < now" --with "exp <= now"
$ vepo run fix-auth --readonly tests/ -- pnpm test    # a Slot exists only for this command
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth                                  # one commit on the current branch
```

Tools that need a directory, such as an editor or a coding agent, get a persistent Slot: `vepo slot create fix-auth` prints its path, and `vepo run fix-auth -- codex "fix token expiry"` runs an agent in one. `vepo land` lists the files it will add, modify and delete; new files that were only picked up from a Slot's disk (not written with `vepo edit`, nor `git add`ed or committed in the Slot) need confirmation on a terminal or `--include-new` in scripts. `vepo slot remove` moves gitignored local files such as `.env` to a recovery folder it prints, instead of deleting them. An agent in a Slot opens its pull request with `vepo export fix-auth --pr`, which writes the branch, pushes it and calls `gh pr create` on the host, so nothing is committed in the Slot.

**Returning to work.** Use `vepo slot path fix-auth` to return to the active directory with its working files and Git staging area intact. Use `vepo slot sync fix-auth` to save working files while keeping the directory. Give a separate task its own name, for example `vepo slot create fix-login`.

**Recovering an interrupted sync.** If a native Slot stops partway through applying changes from the same Git base, stop writers and run `vepo slot create fix-auth` again. Vepo reopens the original directory and resumes when the destination, local files and Git staging area still agree with the saved transition. If recovery stops, keep the Slot and its recovery files intact. Inspect `git diff` and `git diff --cached` in the Slot and compare the named Delta with the destination in the error before retrying.

**Releasing a directory.** Stop writers first. `vepo slot remove fix-auth` saves working files to the Delta and frees the directory for another task. The Delta does not store a separate staged version. If a native Slot has staged changes, release stops even with `--no-capture` or `--drop`. Inspect `git diff --cached` and `git diff` in that Slot. Preserve any version that exists only in the index before unstaging and retrying. Vepo also skips older pooled directories with staged or unreadable indexes so you can recover them in place.

Rust repositories get a warm build in every Slot. Each Slot builds into its own `~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`, and a new one is seeded from the freshest existing build of that repository (the primary checkout's `target/` or another Slot's directory). `vepo run`, `vepo slot env`, `vepo slot create --json` and MCP `vepo_run` set `CARGO_TARGET_DIR` to it, and a Slot's `target/` is a symlink to it (a `target` symlink tracked in the Slot's own git index is left alone), so a shell started directly in the Slot builds incrementally too. A `CARGO_TARGET_DIR` already set in the calling environment of `vepo run` is respected. Source files in a new Slot are newer than the seeded build's dep-info, so the first build recompiles the workspace's own crates but not its dependencies.

Seeding is bounded. Where the filesystem has copy-on-write clones (APFS `clonefile`, Linux `FICLONE`), the clone happens inline within a 3 s budget; on Linux it added 30–310 ms to a lease. Where it does not (for example ext4), a detached, hidden `vepo seed-target` process copies the source into a staging directory and renames it into place only if the Slot's directory is still empty; a Slot whose first build starts earlier simply stays cold. The copy is skipped when the source is larger than `VEPO_CARGO_TARGET_SEED_MAX_GB` (default 8) or the destination lacks free space for it, and the skip is remembered per source (a dot-file next to the Slot directory) so an unchanged source is not re-examined on every `vepo run`. The source is also re-checked just before the rename; if a build started or finished in it meanwhile, the copy is dropped. `VEPO_CARGO_TARGET_SEED=off` disables seeding and `VEPO_CARGO_TARGET_SEED=reflink` allows clones only. The background copy is only started by the `vepo` binary itself; other embedders of `vepo-project` leave the Slot cold on filesystems without clones.

Things to know:

- Every Slot holds its own copy or clone of the target directory. The cache pruner (10 GB / 7 days by default) counts clones at their apparent size, so idle Slot directories without a lease are evicted and seeded again on their next use (cheap on APFS, a background copy elsewhere).
- After a prune, a shell still sitting in a Slot whose lease has ended has a dangling `target` link until the next `vepo run` or `vepo slot create` recreates the directory.
- On Linux, the overlay Slot index used by `vepo run` and a lease on pool Slot 0 can map to the same `CARGO_TARGET_DIR` (both derive the path from the Slot index); do not rely on per-Slot isolation between those two.

When two lines of work edit the same file (`math.py`), plain `git merge` conflicts. `vepo` composes per declaration, tests the combined tree in a warm slot, filters out failing candidates, and lands only what passes:

```console
$ vepo queue --land agent-a agent-b -- pytest
Queue summary (pinned 9e0fdefbb615): accepted=[agent-a, agent-b] solo_failed=[] incompatible=0
Landed verified tree -> HEAD (c5cc3f7ac631)
```

`vepo --help` lists the editing (`read`, `grep`, `symbols`, `edit`, `mv`, `rm`), history (`log`, `rewind`, `undo`, `op`) and Slot commands; `vepo help-all` lists everything, including live IDE mounts (`vepo mount`).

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

- **Deltas:** Content-addressed DAG of semantic operations (Tree-sitter CST across TS/JS, Vue SFC, Rust, Python, Go, Ruby, ERB locals, Swift; JSON, TOML, `.ipynb`, and 2-level YAML / `pnpm-lock.yaml` up to 32 MiB; anchored line hunks and content-addressed blobs).
- **Ruby and ERB** support independent edits to simple Ruby constants and to unique local assignments in standalone ERB tags such as `<% total = items.sum %>`. Templates with control blocks, repeated names, trim markers or simultaneous markup edits fall back to line or file storage.
- **Byte-exact round-trip safety guarantee:** Before accepting any structured lift (AST, JSON, YAML, or TOML), [`crates/vepo-lift/src/lib.rs`](crates/vepo-lift/src/lib.rs) projects the lifted ops back onto the base file and verifies that the output matches the edited file byte-for-byte. If a structured lift cannot reproduce the edit verbatim (or hits unsupported syntax), `vepo` automatically falls back to anchored line hunks and then to a whole-file content-addressed blob. Lifting can never silently corrupt a file.
- **Slots:** On-demand execution environments (`project(base, Delta...)`) that keep dependencies warm, capture source writes back into the Delta, and cache build artifacts per Delta.

## When to use what

Different tools solve different problems. Pick the one that matches your workflow:

| Workload | Recommended tool | Why |
|---|---|---|
| Solo work or 1-3 long-lived feature branches | `git worktree` or [Worktrunk](docs/WORKTRUNK.md) | Zero new concepts, full native Git compatibility, and Worktrunk handles worktree lifecycle cleanly. |
| Interactive history rewriting, stacked commits, and rebase ergonomics | `jj` (Jujutsu) | First-class conflict-as-data history model and effortless commit splitting/squashing. |
| Drop-in syntax-aware Git merge driver only | `Mergiraf` | Standalone, mature AST merge driver without changing how you manage checkouts or test runs. |
| Several lines of work at once (people, scripts or agents), heavy dependencies | **vepo** | Lines of work cost kilobytes instead of checkouts, Slots share warm dependencies, and `compose` / `queue --land` combine and verify them before touching `HEAD`. On a large repository, edit without a directory where you can: a cold Slot of the whole tree opens slower than a sparse worktree or clove. |

## Benchmarks

No published number meets [GOAL.md](GOAL.md)'s proof rules yet. Every Git baseline so far is untuned (no fsmonitor, untracked cache, commit-graph or sparse index), the macOS runs were made on a busy laptop (Apple M4, 1-minute load average 4–42 at the start of each run), and no result file records the vepo revision it measured. macOS rows will be re-measured on an otherwise idle machine. The verdicts below come mostly from a 2-vCPU Linux VM (ext4, with a btrfs repeat; idle for the kernel and end-to-end runs at start load 0.05–0.06, but the requests/vue run started at load 1.5 on 2 cores and the btrfs repeat at 2–3) running vepo `d911353`. All of them predate the 15 December changes on `main`. Sources, conditions and the full list of losses: [docs/BENCHMARKS.md](docs/BENCHMARKS.md#current-verdicts).

| Operation | Verdict | vepo vs best alternative |
|---|---|---|
| Start a line of work and record one edit, Linux kernel | **Win** | 8.1 vs 127.5 ms (`git switch -c` + commit, untuned Git) |
| Repeat search (warm index), Linux kernel | **Win** | 84 vs 449 ms (ripgrep). Building the index costs about 50 s of CPU and 2.6 GB once |
| Combine two lines of work into a named result | **Win** | 1.2–1.8× (`git merge-tree` + `commit-tree` + `branch`) |
| Eight agents in parallel, vuejs/core, search to land | **Win, 1.35×** | 10.5 vs 14.2 s (ext4), 10.4 vs 14.4 s (btrfs) |
| Untracked files carried into the next line of work | **Win** | 0 of 5 (Slot) vs 5 of 5 (reused Git directory, until `git clean`) |
| Open runnable directories, vuejs/core (pnpm) | Win, narrow against clove | 4 directories: 222 vs 296 ms (clove, btrfs). 16 on ext4: 1.45 vs 1.17 s, a loss |
| Switch and test, edit and test, lockfile switch, Rust builds | Tie | Test and build time dominate: 3.84 vs 3.86 s; 3.98 vs 4.08 s |
| `git status` inside a Slot | Tie | 120 vs 119 ms (kernel) |
| Open a directory on the Linux kernel, cold Slot | **Loss, 8–20×** | 1: 3.95 vs 0.38 s; 4: 15.7 vs 0.80 s (sparse worktree). clove (whole tree): 0.72 s for 1 on btrfs. macOS (busy laptop, start load 32), 4: 14.2 vs 1.57 s |
| First search query (cold index) | **Loss** | Kernel 632 vs 449 ms (ripgrep); vuejs/core regex 12.5 vs 8.8 ms |
| Millisecond operations on small repositories | Loss or tie | requests: start and edit 8.7 vs 8.1 ms, land 8.9 vs 8.2 ms. Bare `git merge-tree` is 1.2–1.8× faster than `vepo compose` |

A cold kernel Slot holds the whole tree and the sparse worktree only `lib/`, but clove is a whole tree too and still wins. A warm Slot pool closes most of the gap (4 directories: 1.42 vs 0.80 s on ext4, 1.48 vs 1.57 s on macOS, busy laptop at start load 32).

**Merge quality.** Replaying 186 real two-parent merges from requests, mermaid, serde, cobra and express ([`scripts/merge_replay_bench.py`](scripts/merge_replay_bench.py)), vepo reproduces 158 exactly (Git 154, Mergiraf 159) with zero regressions against Git: wherever `git merge-file` merges a file cleanly, vepo's result is identical. In 4 files Git leaves conflicted, vepo's clean result differs from the human merge. Measured after `1251492`; the lifter has changed since (details in [docs/BENCHMARKS.md](docs/BENCHMARKS.md#merge-quality)).

## Agent and IDE setup

Opt in per repository with `vepo init`, then wire your harness by integration tier:

- **Tier 1 (Full Slot integration + hooks + MCP):**
  - **Codex:** `vepo setup codex --global` (Codex CLI shim, hooks, and lazy read-only MCP; see [docs/CODEX.md](docs/CODEX.md))
  - **Claude Code:** `vepo setup claude` (`WorktreeCreate` / `WorktreeRemove` hooks + MCP; see [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md))
- **Tier 2 (MCP + hydrate hooks):**
  - **Cursor, Windsurf, Zed, VS Code, OpenCode, Gemini CLI:** `vepo setup <tool>` (e.g. `vepo setup cursor`; also `vepo setup rg` for the optional ripgrep fast-path shim and `vepo setup merge-driver`; see [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md))

Run `vepo doctor` to verify shims, repo opt-in, active slots, indexes, and backend readiness. Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta`, and global `vepo mcp` never creates `.vepo/` in non-opted-in repos.

## Local metrics

`vepo` records lightweight, local-only operational metrics so you can inspect which build ran, how much overhead `vepo` adds on top of your command, where lifting falls back from declarations to lines or blobs, what fails, and how often saves are large.

- **What is recorded:** five event kinds (`command`, `run`, `save`, `mcp_tool`, `slot_bypass`) containing only numbers, booleans, timestamps, enums (command/tool/language/outcome categories), build identity (`sha`, `dirty`), a random repository ID (`.vepo/store-id`), and random operation IDs.
- **`slot_bypass`:** emitted at most once per process when a process holding a lease (`VEPO_SLOT_DIR` and `VEPO_LEASE_SOCK` set) runs with its working directory outside that Slot. It carries only the surface (`cli`, `rg_shim` or `mcp`), never a path; `vepo stats` shows the counts. The `cli` and `mcp` surfaces only detect env-based leases (`VEPO_LEASE_SOCK` set: `vepo slot env` / `slot create --json` flows such as the Codex shim); zero-env `.vepo-slot-meta` flows (Claude Code, Cursor) are only seen by the `rg_shim` surface. Host-side commands (`slot`, `lease`, `stats`, `setup`, `gc`, `cache-prune`, `help-all`, `merge-driver`) never count, and `vepo mcp` started inside the Slot's host repo does not either.
- **What is never recorded:** file names, paths, command arguments, error messages, Delta names, or file contents. Nothing is ever sent over the network.
- **Where files live:** `~/.local/share/vepo/events/<UTC-date>.jsonl` (override the base directory with `VEPO_DATA_DIR`), created with `0700` directory and `0600` file permissions and automatically pruned after 90 days.
- **Inspecting metrics:** run `vepo stats` (defaults to `--since 7d`; supports `--since 24h`, `--all`, `--json`, and `--compare <sha> <sha>`). `vepo stats` is strictly read-only.
- **Turning it off:** set `VEPO_EVENTS=off`. Commands record nothing and create no files; clients also tell active lease daemons not to record for that request (background autosave ticks honor the daemon's startup environment until the lease is restarted).

## Why shouldn't I use vepo?

- **You only run 1-2 long-lived branches at a time:** `git worktree` or Worktrunk is simpler and has zero extra machinery.
- **You need Windows support:** Only macOS (APFS) and Linux are supported today.
- **You need hard VM isolation for untrusted code:** `vepo` provides directory separation and optional OS-level `--readonly` enforcement (Seatbelt on macOS, mount namespaces on Linux), not a VM or container boundary.
- **You need zero-copy Slots on ext4:** `vepo run` uses Linux `overlayfs` when mount namespaces are available, but `vepo slot` and leased Slots use reflink copies, which are copy-on-write on btrfs and XFS and plain copies on ext4.

## Status

`vepo` is **pre-1.0** (`v0.1.0`). Core workflows, Delta storage, and the merge queue are tested on macOS and Linux CI ([docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md)), while CLI flags and internal formats may still evolve before `1.0`.

| Platform | `vepo run` (`--backend auto`) | `vepo slot` / leases | Notes |
|---|---|---|---|
| **macOS (APFS)** | Warm skeleton (`clonefile(2)`) | Warm skeleton (`clonefile(2)`) | Explicit `--backend fskit` available on macOS 15.4+ with a signed FSKit extension ([docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md)). |
| **Linux** | `overlayfs` (mount namespace; skeleton fallback) | Skeleton projector (reflink on btrfs/XFS, copy on ext4) | Benchmarked on btrfs in a VM (see Benchmarks). Linux FUSE is a target architecture, not implemented yet. |
| **Windows** | Unsupported | Unsupported | Not planned for initial releases. |

**Sandbox and dependency scope:** `vepo run --readonly <path>` enforces read-only paths via Seatbelt on macOS (nested Seatbelt may warn and continue without an inner policy) and mount namespaces on Linux. Raw `vepo slot` checkouts run external agents directly without Seatbelt. To give each slot a private copy-on-write `node_modules` for mutable installs, pass `--writable-deps` or set `writable_deps = true` in `vepo.toml`.

### Fast per-repo checks

Set `check_cmd` in `vepo.toml` to the command that verifies a change quickly (this repository uses [`scripts/check.sh`](scripts/check.sh): `cargo fmt --check`, then clippy and tests for only the changed crates and their dependents; CI still runs the full suite):

```toml
check_cmd = "scripts/check.sh"
```

```console
$ vepo check fix-auth                   # runs check_cmd in a Slot of the Delta (Delta defaults to $VEPO_DELTA or the current leased Slot's)
[vepo check] passed in 12.3s
$ vepo check fix-auth -- my_test        # extra args are appended to check_cmd
```

`vepo check` goes through the same path as `vepo run` (same Slot, environment and `CARGO_TARGET_DIR`) but always with `--no-capture`: a check verifies, so source writes it makes are discarded instead of lifted into the Delta. A formatter that rewrites files should therefore run as `fmt --check`, not `fmt`. The exit code is the command's, the last line is the wall time, and the MCP tool `vepo_check` (`delta`, `args`) returns `exit_code`, `passed`, `wall_ms` and the output. Without `check_cmd`, it fails and says what to add.

`check_cmd` is read from the host checkout's `vepo.toml`, not the Delta's, so a Delta cannot change what the check runs; a Delta that adds or edits `check_cmd` takes effect once it lands.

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
| [GOAL.md](GOAL.md) | What vepo is for and the rules its performance claims follow |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Head-to-head method, fixtures, per-tool results and losses |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Delta DAG, three-tier lifter, composition algebra, and projectors |
| [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md) | Agent harness integrations (`vepo setup` + `vepo slot`) |
| [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) | MCP server, hooks, and `vepo merge-driver` |
| [docs/COMPARISON.md](docs/COMPARISON.md) | Full ecosystem comparison and benchmark methodology |
| [docs/PERFORMANCE_TARGETS.md](docs/PERFORMANCE_TARGETS.md) | Internal latency, large-artifact and disk budgets (regression gates) |
| [docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md) | Verified CI runs, runner/backend matrix, and OS enforcement scope |
| [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) | macOS 15.4+ FSKit and Linux FUSE VFS architecture |
| [docs/V2_ROADMAP.md](docs/V2_ROADMAP.md) | v2 roadmap, monorepo targets, and workflow integration plan |
| [CHANGELOG.md](CHANGELOG.md) | Release history and notable changes |

## License

[GPL-3.0](LICENSE)

### Linux read-only paths

With the Linux overlay, directory backend or an active lease, `vepo run name --readonly tests -- command` makes the projected `tests` directory read-only for that command and its subprocesses. The same applies to `readonly_paths` in `vepo.toml`. Use existing repository-relative paths without symlink components. A missing path, missing mount tools or unavailable user namespaces stops the command. Other directories remain writable. Direct shell access to a leased directory is outside the scope of this flag.
