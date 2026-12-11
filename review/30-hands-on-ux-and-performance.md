# Hands-on UX & Performance Notes

Reviewer's own session, 2026-12-10, vepo `8d95158` (release build), macOS 15 / Darwin 24.0.0, Apple Silicon (10 cores, 16 GB), APFS volume at 96 % full (38 GiB free). Timings were taken while other review agents were also loading the CPU, so treat absolute numbers as ±30 %. The ratios are more reliable.

Test repos (scratch clones, not committed):
- **unjs/ufo**: small TS library, pnpm, vitest, about 12.7k files in `node_modules`, 489 tests.
- **pallets/itsdangerous**: small Python library with an editable `uv` `.venv` and pytest, 297 tests.

---

## 1. First-run experience (README quickstart, verbatim)

| Step | Result | Notes |
|---|---|---|
| `vepo init` | 0.35 s, clean `git status` | Good: no tracked files are touched. |
| `vepo new agent-a` | 27 ms | Instant, as advertised. |
| `vepo status` | Clear one-screen summary | Good. Includes a "Conflict Radar". |
| `vepo symbols` | Works | **Gives byte offsets in alphabetical order, not line numbers in source order.** Agents and humans think in lines. Line numbers in source order would be more useful. |
| `vepo grep` | 18 ms, `path:line: text` format | Good, and familiar. |
| `vepo edit --replace/--with` | Lifted to `[T1] decl:hasLeadingSlash#body` | Good. The diff output is readable. |
| `vepo run agent-a -- pnpm vitest run` | Cold 4.8 s (2.8 s skeleton build), **warm 1.6 s, mount 6 ms** | A native `pnpm vitest run` took 2.75 s. Warm vepo is not slower than native here. |
| `vepo run -- node -e …` | 92 ms total | Low overhead per invocation. |
| `vepo compose a b` | Reports 0 conflicts as expected | Good. |
| `vepo conflicts <ref>` | **Prints raw JSON** | No human-oriented view: no diff3, no "ours/theirs" text. This is the main moment a human needs help, and the output is a machine dump. |
| `vepo verify <conflicted>` | Refuses to run and exits 2 | Fixed since the prior review (research/06), which saw it run the stale tree and exit 0. |
| `vepo land` (dirty tree) | Refuses, naming the dirty file | Safe, but stricter than git: an unrelated dirty file (`src/index.ts`) blocks landing a delta that never touches it. Could be relaxed to "refuse only if paths overlap". |
| `vepo land` (clean tree) | Fast-forwards current branch, works | Good. |
| `vepo status` after land | `agent-a` / `agent-b` flagged "behind HEAD — run `vepo rebase`" | **Misleading**: their content is already in HEAD. Status should detect "already landed / contained" and suggest `drop`. |

CLI surface: **41 top-level subcommands** (`init new fork status watch top list drop gc log op undo rewind unrecord read grep symbols ls edit rm mv split open diff compose conflicts resolve run mount unmount lease serve try apply rebase verify export land queue mcp`). Compare: Worktrunk has about 6 core verbs and `git worktree` has 7. Many `vepo run` flags (`--vm`, `--remote-host`, `--sudo`, `--net-isolate`, `--readonly`, `--env-file`, `--on-mount`, `--no-capture`, `--writable-deps`) **have no help text**. The learning curve is steep, and the help output doesn't flatten it.

---

## 2. Merge semantics: a regression versus plain git (CONFIRMED)

**Same function, disjoint lines → vepo conflicts; `git merge` merges cleanly.**

```
# ufo/src/parse.ts, parseURL() (~45 lines)
p1: line 58   `protocol: _proto.toLowerCase(),`  -> `... /* p1 */,`
p2: line 80   `if (protocol === "file:") {`      -> `if (protocol === "file:" /* p2 */) {`

vepo compose p1 p2   -> 0 ops, 1 conflict: decl:parseURL#body "Concurrent edits to declaration"
git merge g1 into g2 -> "Auto-merging src/parse.ts", clean, both edits present
```

The cause is that a Tier-1 `ReplaceDecl` key is the whole declaration body, and `algebra.rs` has no line-level 3-way fallback inside a declaration (grep: no diff3/merge3; `similar` is used only for display and in `hunk_lift.rs`). Two agents fixing different bugs in one large function, or a big React component, or a long `main()`, is probably the most common parallel-edit collision in practice. On that case vepo is **worse than git**. `docs/COMPARISON.md`'s benchmark (0/3 vs git 2/3) only tests scenarios that favor the AST model: doc vs. body, append-at-end, and JSON keys.

**Recommendation:** when two `ReplaceDecl` ops hit the same key, run a 3-way line merge of the two bodies against the base body (diffy or the `similar` crate). Report a conflict only if that fails. Add the case above to the benchmark so the comparison is honest.

---

## 3. Critical bug: `--backend auto` silently runs commands in an unrelated Lima VM (CONFIRMED)

In a Python repo (`pyproject.toml` present), on a Mac with **any** Lima VM running:

```
$ vepo run py1 -- echo hello            # prints NOTHING, exit 0, exec=368ms
$ vepo run py1 -- sh -c 'echo hi; exit 3'  # prints NOTHING, exit 3
$ vepo run py1 -- .venv/bin/pytest -q   # prints NOTHING, exit 127
$ ls .vepo/                             # vm-stage/ appeared
```

Chain of causes:
1. `crates/vepo-cli/src/main.rs:481-497`: `auto` on macOS calls `has_hardcoded_path_ecosystem(repo)` and, if true, uses `MacMicroVMProjector::detect_running_lima_vm()`.
2. `crates/vepo-project/src/mac_vm.rs:37-55` returns **the first VM whose status is Running, whatever its name**. On this machine that was `barry-sessions-67f6…`, a VM belonging to a different project. vepo stages the repo into that VM and executes there. **This is a confidentiality and integrity problem**: user code and commands go into a VM the user never chose, which another project may own.
3. `mac_vm.rs` runs with `.output()` and never streams, but `main.rs:1864-1867` sets `stream_output = true` for `backend == "auto"` and therefore skips the final `print!` (main.rs:1899). **All stdout and stderr are lost.**
4. The VM has no `.venv/bin/pytest` at that path, hence exit 127.

With `--backend mac-skeleton` forced, everything works: 297 tests pass, and the slot's `PYTHONPATH` isolation correctly imports the delta's edited `encoding.py` from `~/.cache/vepo/skeletons/.../slot-0/src`. That is a good feature.

**Fix:** never auto-select a VM. Require `--backend mac-vm --vm <name>` or `[backend] vm = "<name>"` in `vepo.toml`, or at least only a VM vepo created itself with a `vepo-` name prefix. Compute `stream_output` from the *resolved* projector, not the requested string, or have every projector honor `stream_output`. Add a test that runs `echo` through every backend and asserts the output arrives.

---

## 4. Performance

### 4.1 Setup cost: vepo's real advantage

| | 8 git worktrees | 8 vepo deltas |
|---|---|---|
| Create | 502 ms (`git worktree add` ×8) | ~0.2 s (`vepo new` ×8, 27 ms each) |
| Make runnable (deps) | **22.6 s** (`pnpm install --prefer-offline` ×8 in parallel, warm pnpm store) | **first run 2.8 s cold skeleton, once per base**, then 6 ms mounts |
| Disk per copy | **~154 MB** (`du`, mostly `node_modules` hardlinks/links into the pnpm store) | **7.3 MB for the whole ufo skeleton pool** (2 base oids); deltas are KB in `.vepo/` (48 KB) |

### 4.2 Steady-state execution: parity

| Workload (ufo, 8 in parallel) | Worktrees (deps installed) | vepo warm |
|---|---|---|
| 8 × `pnpm vitest run` (489 tests each) | 13.0 s, 9.9 s, 7.9 s | 8.6 s, 8.9 s, 8.4 s |
| 8 × trivial command (`cat package.json`) | 90–130 ms | 131–156 ms (first wave 725 ms) |
| 1 × trivial command | ~5 ms | 30–90 ms |

For CPU-bound tests, vepo and prepared worktrees are equivalent. The ~25–80 ms fixed overhead per `vepo run` (snapshot, sandbox-exec, capture) only matters for very chatty agents that run many tiny commands. **The concurrent-scaling regression in research/06 (2.5 s per 8-wide wave on a 5k-file repo) is much better on this small repo (~145 ms).** I did not re-run the 5k-file case here, so don't take that as proof it's fixed at scale.

### 4.3 Cache hygiene

- `~/.cache/vepo` on this dev machine is **4.4 GB**: 1.6 G skeletons (**165 repo dirs**, mostly leaked by test runs), 1.5 G `cargo-target`, 1.3 G `dep-envs`. The test suite should point `VEPO_DEP_CACHE_DIR` and the other cache roots at a tempdir. Users will need `vepo gc --all`, and nothing prompts them to run it.
- **`vepo gc --dry-run` proposes deleting `skeletons/<hash>/.vepo-repo-root`**, a marker *file*, reported as a "stale skeleton pool". SUSPECTED bug: if `gc --all` relies on that marker to map a cache dir back to its repo, deleting it orphans the pool.
- Note that `du` on APFS counts cloned blocks as if they were full copies, so physical usage is lower than shown.

---

## 5. Code smells noticed in passing

- `mac_skeleton.rs:156-184` `has_missing_workspace_node_modules` hardcodes `["packages","apps","engine","libs","sdk"]` instead of reading the `pnpm-workspace.yaml` globs. Monorepos with `services/*` or `tools/*` silently get the wrong detection.
- `mac_skeleton.rs:1100-1135` builds the Seatbelt profile by `format!`-ing paths into an SBPL string with no escaping. A repo path containing `"` breaks the profile. That's an edge case, but it's a sandbox boundary.
- `main.rs` is 2,784 lines with all 41 subcommands dispatched inline. Option parsing, policy (for example backend selection), and output formatting are interleaved. The `stream_output` bug in §3 is a direct consequence: the decision about how output is printed is made in the CLI from a string, far from the projector that actually decides.
- The Python `PYTHONPATH` injection (`vepo-project/src/lib.rs:262-282`) triggers on `pyproject.toml` OR `setup.py` OR `.venv/`, and prepends `slot/src` + `slot`. Reasonable heuristic, but undocumented, and a project using a flat layout with a conflicting top-level module name could shadow stdlib/site-packages.

---

## 6. Bottom line from hands-on use

- **When it works, the core loop is good.** Instant deltas, warm runs at native speed, zero `pnpm install` per agent, tiny disk use, safe `land`, and a `verify` that now correctly refuses conflicts.
- **Two findings would hurt real users first:** the false conflicts on same-function edits (worse than git), and the silent hijack of an arbitrary Lima VM, with lost output, for every Python repo on a Mac where any Lima VM is running.
- **UX polish gaps:** JSON-only conflict view, byte-offset symbols, stale "behind HEAD" after landing, 41 commands with undocumented flags.
