# Using `vepo` with OpenAI Codex CLI

`vepo slot` is a harness-agnostic warm workspace primitive that gives Codex CLI an isolated, dependency-warm directory (`node_modules`, Cargo/Python/Go caches, per-slot service ports) **without** `git worktree` checkout overhead or re-installing dependencies. Codex uses its native file and shell tools directly inside the slot, and `vepo` lifts edits back into a semantic Delta for conflict-free composition, verification, and landing.

## 1. Zero-Friction Setup (`vepo setup codex --global`)

Opt in per repository and install the global Codex CLI shim, hooks, and lazy read-only MCP server in one step:

```bash
vepo init
vepo setup codex --global
vepo doctor
```

When launching `codex` in an opted-in repository, look for the `[vepo] workspace ready` banner. Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta` without extra environment setup. Pass `-C <dir>` or set `VEPO_NO_SHIM=1` to bypass the shim for a single invocation.

To undo the setup, run `vepo setup codex --global --uninstall`. It removes vepo's hooks, the shim, and the `[mcp_servers.vepo]` block it added to `~/.codex/config.toml` between the `# BEGIN vepo-mcp` and `# END vepo-mcp` lines; the rest of that file is left byte for byte as it was, and a `[mcp_servers.vepo]` table without those markers is not touched. `vepo setup codex-app --uninstall` removes the table with or without the markers, including its `[mcp_servers.vepo.*]` sub-tables, and likewise changes nothing else in the file.

## Verify a Vepo upgrade

Record the full source revision, executable SHA-256, and `vepo --version` output for the candidate. Stage the candidate at a separate path and keep a copy of the previous executable before replacing the default. Leave experimental builds at explicit paths so an experiment can record and select its own executable.

Check `command -v vepo` and `vepo --version` in the launch shell. The terminal shim uses `VEPO_BIN` when set and otherwise looks up `vepo` on `PATH`. When the shim creates or resumes a Slot, it snapshots that executable for the lifetime of the launch. The Slot commands, bare `vepo` calls from shell tools and hooks, and the Vepo MCP command use the copy. The shim disables Codex login shells for that launch so a login profile cannot put another Vepo executable ahead of it. The shell still inherits the environment of the launching process. A resumed terminal launch selects the current executable again. Existing processes keep their copies until they exit.

Start a fresh terminal Codex session from a disposable opted-in repository. Omit `-C` so the shim creates a Slot and prints the source and pinned MCP command. Inside it, record `command -v vepo` and `vepo --version`, make a small disk edit, and use `vepo_read` to confirm the edit reached that Delta. Check the Vepo trace for the MCP build and repository, and check the hook trace for the same build. Run the fixture's configured check and verify the host file still contains the original bytes. On macOS, compare the server's executable inode from `lsof -a -p <mcp-pid> -d txt` with `stat -f %i <pinned-executable>` to distinguish the running server from a path shown in configuration.

If `codex exec` reports that interactive approval is unavailable, use an invocation-specific approval for the read used by the fixture. Add `-c 'mcp_servers.vepo.tools.vepo_read.approval_mode="approve"'` to that smoke command. This keeps the approval scoped to one read-only tool.

Codex 0.177.1 matches shell and unified command execution as `Bash`. `vepo setup codex` writes the `PostToolUse` matcher `apply_patch|shell|Bash`. Earlier builds wrote `apply_patch|shell`. Running `vepo setup codex` again (with or without `--global`) rewrites that entry to the current matcher and prints `updated: the PostToolUse hook now also matches Bash`, provided the entry is exactly the one vepo wrote: the matcher `apply_patch|shell` and the single `vepo slot sync --from-hook` command hook. An entry with another matcher, another hook next to vepo's or an extra setting on the hook is left unchanged; add `Bash` to it by hand as in the example below. Review the updated hook in Codex either way. A `SessionEnd` checkpoint can succeed even when the per-tool matcher misses shell calls. Compare trace timestamps around the MCP read to verify both checkpoints.

Record what the check actually ran. This repository's `vepo check` can run formatting only when no Rust crate changed. On macOS, a check running inside Seatbelt may also fail to launch a second Seatbelt sandbox. If you need to verify those cases, run the same revision's targeted tests from a shell outside the outer sandbox on a suitable host, with the tests' own isolation enabled. Keep both results in the release evidence.

## Staying in the Slot

The shim, `scripts/vepo-codex` and the `vepo mcp` server when it runs in a Slot (`initialize` `instructions`, which Claude Code and other MCP clients show to the model) all give the agent the same guidance, defined once in `crates/vepo-project/src/slot_guidance.rs`:

> You are working in a vepo Slot (<slot dir>, Delta <delta>), an isolated checkout with warm builds. Build, test and check here; if vepo.toml sets check_cmd, run `vepo check` (Delta defaults to the current Slot). Do not cd to the primary checkout and do not create git worktrees. Do not run git commit or git push in the Slot: open the PR with `vepo export <delta> --push --pr --title <t> --body <b>` (or the MCP vepo_export tool with push and pr). Keep recovery and scratch data outside the Slot pool (~/.vepo/...): use $TMPDIR or ~/.cache/<name>. Prefer vepo MCP tools (vepo_grep, vepo_find_files, vepo_context, vepo_find_symbol, vepo_read) for fast indexed repo search and symbol/outline reads; fall back to rg for untracked/node_modules files.

The shim and script skip the injection when you already pass `developer_instructions` or set `VEPO_CODEX_NO_MCP_HINT=1`. The shim is generated: after upgrading vepo, re-run `vepo setup codex --global` to regenerate `~/.local/bin/codex` with the current text.

## 2. Manual `vepo slot` Primitive

```bash
# 1. Create (or reuse) a Delta and warm slot — stdout is ONLY the slot path
SLOT=$(vepo slot create feat-auth)

# 2. Point Codex at the slot (interactive or headless `codex exec`)
codex -C "$SLOT" "Add JWT refresh token rotation and unit tests"

# 3. Capture edits back into Delta `feat-auth` and release the warm slot
vepo slot remove feat-auth

# 4. Inspect, verify, and land cleanly on your host checkout
vepo diff feat-auth
vepo land feat-auth --delete   # add --include-new to commit files the agent created
```

`vepo land` lists the files it will add, modify and delete. Files the agent created in the Slot were only picked up from disk, so `land` asks before committing them on a terminal and otherwise refuses with `NEW_FILES_UNCONFIRMED` until you pass `--include-new` (alias `--yes`). Files written with `vepo edit` or the MCP edit tools, or staged or committed with Git in the Slot, need no confirmation. `vepo slot remove` moves gitignored local files (for example `.env`) that the Delta does not hold to a `.recovery-<delta>-*` folder beside the Slot pool and prints it; `vepo gc` removes a repository's recovery folders older than 30 days, and those older than 7 days beyond the newest 20; it never removes one younger than 7 days.

A private Slot also honors new ignore rules in its own directory at checkpoint time. These protect untracked local files. Files already in the Git base or Delta keep their edits even if a new rule matches them. Adding a path with `git add -N` alone does not count as confirmation. After a saved deletion, a new file with the same name needs its own confirmation. Ambiguous older staging records may also prompt.

## Opening a pull request from a Slot

An agent in a Slot cannot commit or push, and does not need to. `vepo export` writes the Git branch objects on the host without a working tree, then pushes and opens the PR with the GitHub CLI:

```bash
vepo export feat-auth --pr --title "Fix token expiry" --body-file pr.md   # branch defaults to vepo/feat-auth
```

Run it from the Slot directory; `VEPO_LEASE_SOCK` routes it through the host-side lease daemon, which also lifts pending Slot edits first. Re-running after more edits fast-forwards the branch and prints the existing PR URL. From a Slot, exports to the host's checked-out branch or the remote's default branch, and `--force` on a branch vepo did not create, are refused; run those from the host shell. `--remote` must be a configured remote name. Other flags: `--base`, `--draft`, `--remote`, `--branch`, `--force` (overwrite a diverged remote branch), `--json`. Needs `gh` on `PATH` (or `VEPO_GH_BIN`) authenticated on the host. If the remote is not GitHub or `gh` is unusable, the branch is still pushed and the command exits non-zero. MCP agents call `vepo_export` with `pr: true`.

Or use the included one-command launcher [`scripts/vepo-codex`](../scripts/vepo-codex):

```bash
./scripts/vepo-codex feat-auth -- "Add JWT refresh token rotation"
./scripts/vepo-codex fix-ci --base origin/main --exec -- "Fix the failing unit test"
```

## 2. Parallel Codex Agents with Semantic Merge

Run multiple Codex instances concurrently against the same repository (even forked from a shared parent Delta), then compose them semantically:

```bash
SLOT_A=$(vepo slot create agent-a)
SLOT_B=$(vepo slot create agent-b)

codex exec -C "$SLOT_A" "Add export helper foo() in src/utils.ts" &
codex exec -C "$SLOT_B" "Add export helper bar() in src/utils.ts" &
wait

vepo slot remove agent-a
vepo slot remove agent-b

vepo compose agent-a agent-b --as combined
vepo queue combined -- npm test
```

This checks the combination and leaves the Delta in place. Automatic queue publication is unavailable because the check cannot establish which source tree ran.

## 3. Live Checkpointing via `.codex/hooks.json`

Copy [`examples/codex/hooks.json`](../examples/codex/hooks.json) to `.codex/hooks.json` in your repository (and approve it with `/hooks` in Codex) to automatically checkpoint Codex's edits into the Delta after edits/commands and at session end:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "apply_patch|shell|Bash",
        "hooks": [
          {
            "type": "command",
            "command": "vepo slot sync --from-hook"
          }
        ]
      }
    ],
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "vepo slot sync --from-hook"
          }
        ]
      }
    ]
  }
}
```

How `--from-hook` works:
- Reads Codex's hook JSON (`{"cwd": "/path/to/slot-0", ...}`) from stdin.
- Automatically locates the owning repository via the `.vepo-repo-root` marker in the slot's cache tree (no `-C <repo>` needed).
- If `cwd` is **not** a `vepo` slot (for example, a normal non-vepo Codex session), it exits `0` quietly.
- An implicit sync or release hook checks the resolved lease before writing and exits quietly if its inherited Slot directory now belongs to a different lease socket. When `VEPO_SLOT_SESSION` is present, a matching inherited directory or socket also identifies hooks from a prior lease of the same Delta. Hooks without an identifiable Slot binding still resolve the current Slot by path.

## 4. `vepo slot` Command Reference

| Command | Purpose |
|---|---|
| `vepo slot create [<name>] [--from-hook] [--base <ref>] [--from <delta>] [--json]` | Create/reuse Delta + warm slot; prints **only** the slot directory path to stdout |
| `vepo slot sync [<name\|path>] [--from-hook] [--json]` | Lift slot edits into the Delta and project external Delta edits back into the slot |
| `vepo slot remove [<name\|path>] [--from-hook] [--no-capture] [--discard-staged] [--drop] [--drop-empty] [--json]` | Final-capture edits into the Delta and release the warm slot (accepts Delta name or slot path). A native Slot with staged-only changes that differ from the working tree stays open unless `--discard-staged` is passed |
| `vepo slot path <name\|path>` | Print the active slot directory path for `<name>` (exits non-zero if no slot is active) |
| `vepo slot env <name\|path>` | Print shell `export` lines (`CARGO_TARGET_DIR`, `GOCACHE`, `VEPO_SLOT`, `VEPO_SLOT_DIR`, `VEPO_PORT_OFFSET`) for an active slot |
| `vepo slot ls [--json]` | List all active warm slots |

In the JSON from `vepo slot create` and `vepo slot ls`, `delta_id` is the last revision the lease acknowledged and `base_oid` identifies its Git base. `projected_delta_id` reports that saved revision when the lease confirms it is the Slot's baseline. A merged checkpoint awaiting projection, a pending transition or an older daemon yields `null`. Unsaved disk edits can still coexist with a projected baseline. Use `vepo slot sync` to reconcile the Slot before a handoff.

*(Note: The exact same `vepo slot create` / `vepo slot remove --from-hook` contract also works as a Claude Code `WorktreeCreate` / `WorktreeRemove` hook.)*

## 5. Session Resume, Ref Resolution, and Projector Notes

- **Resuming sessions (`A02`):** `.vepo/codex-last-task` is repository-wide and does not pair individual Codex conversations. If you run multiple Codex sessions in the same repository, set `VEPO_TASK=<delta>` to select a specific Delta on resume.
- **Ref precedence (`A06`):** `HEAD` selects the Git commit when present. Use the Delta ID to read a Delta named `HEAD`.
- **Slot vs. run projector selection (`A09`):** Unix slots use the warm skeleton projector. Automatic backend selection for a separate `vepo run` may choose Linux OverlayFS.
