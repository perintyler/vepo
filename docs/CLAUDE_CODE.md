# Using `vepo` with Claude Code (`WorktreeCreate` / `WorktreeRemove`)

Claude Code's `--worktree` flag and `isolation: "worktree"` subagents support custom workspace backends via `WorktreeCreate` and `WorktreeRemove` hooks. Wiring them to `vepo slot` lets Claude Code use its **native** `Read`, `Edit`, and `Bash` tools inside warm, dependency-ready slots—with zero `pnpm install` delay and AST-level semantic composition afterward.

## Setup

Run `vepo setup claude` inside your repository to wire the `WorktreeCreate` / `WorktreeRemove` hooks into `.claude/settings.json` and register the `vepo` MCP server in `.mcp.json` (with `--global`: `~/.claude/settings.json` and `~/.claude.json`). Starting the MCP server and calling its read and search tools never creates `.vepo/` in a checkout that has not run `vepo init`; its tools that write or run (for example `vepo_delta_create`, `vepo_edit`, `vepo_run`) create the store on first use. Run `vepo init` in the checkout Claude Code starts in:

```bash
vepo init
vepo setup claude
vepo doctor
```

The `WorktreeCreate` hook (`vepo slot create --from-hook`) creates the store in the checkout the session started in when there is none. A session started in a linked Git worktree (`git worktree add`) of an initialised checkout therefore gets a store of its own, which shares no Deltas with the main checkout's; the hook says so on stderr (`[vepo] note: creating a separate vepo store in linked Git worktree ...`). To work on the main checkout's Deltas, start the session there.

Or manually merge [`examples/claude/settings.json`](../examples/claude/settings.json) into `.claude/settings.json` (or `~/.claude/settings.json`):

```json
{
  "hooks": {
    "WorktreeCreate": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "vepo slot create --from-hook"
          }
        ]
      }
    ],
    "WorktreeRemove": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "vepo slot remove --from-hook"
          }
        ]
      }
    ]
  }
}
```

## Before the first session

These apply to any agent or person using vepo in a repository for the first time. The [README](../README.md#first-use-in-a-repository) has the same list with examples.

- **Where vepo works.** Run `vepo init` once in the primary checkout. Slots opened by the hooks find that store by themselves. A linked Git worktree made with `git worktree add` does not use it: the store belongs to one checkout. Commands that need the store fail there with a message that names the main checkout (``vepo not initialized at <worktree>: this is a linked Git worktree of <main>, and the vepo store is in that checkout``) and gives both ways on: `vepo -C <main> <command>` reaches the existing Deltas and uses the main checkout's `HEAD` and files, and `vepo init` in the worktree creates a separate, empty store. `vepo doctor` names the main checkout as well. `vepo slot create`, the `WorktreeCreate` hook and the MCP tools that write create the separate store without being asked (`slot create` and the hook print a note on stderr); the MCP tools `vepo_delta_list` and `vepo_status` return a `note` naming the main checkout while the worktree has no store.
- **Base.** A new Delta is anchored at the `HEAD` of the checkout vepo runs on, whatever branch that is. Pin it with `vepo new <name> --base origin/main` or `vepo slot create <name> --base origin/main`. `vepo compose`, `vepo compare` and `vepo experiment` only accept Deltas on one base, and `vepo queue` and `vepo land` need that base to be the current `HEAD`; `vepo rebase <name>` re-anchors a Delta whose base is behind.
- **Checks.** `vepo check` (and the MCP tool `vepo_check`) runs `check_cmd` from the primary checkout's `vepo.toml`, not from the Slot's or the Delta's copy. Without one it fails with ``no `check_cmd` configured``. `vepo verify <name> -- <command>` runs a command against the Delta with no configuration.
- **Export.** `vepo export <name> --branch <branch>` only writes a local branch on the host. Nothing reaches the remote until `--push` or `--pr` is given; see [Opening a pull request from a Slot](#opening-a-pull-request-from-a-slot).

## Staying in the Slot

When it runs in a Slot, the `vepo mcp` server sends the following in its `initialize` `instructions` (nothing outside a Slot) (Claude Code shows it to the model; Codex gets the same text from its shim), defined once in `crates/vepo-project/src/slot_guidance.rs`:

> You are working in a vepo Slot (<slot dir>, Delta <delta>), an isolated checkout with warm builds. Build, test and check here; if vepo.toml sets check_cmd, run `vepo check` (Delta defaults to the current Slot). Do not cd to the primary checkout and do not create git worktrees. Do not run git commit or git push in the Slot: open the PR with `vepo export <delta> --push --pr --title <t> --body <b>` (or the MCP vepo_export tool with push and pr). Keep recovery and scratch data outside the Slot pool (~/.vepo/...): use $TMPDIR or ~/.cache/<name>. Prefer vepo MCP tools (vepo_grep, vepo_find_files, vepo_context, vepo_find_symbol, vepo_read) for fast indexed repo search and symbol/outline reads; fall back to rg for untracked/node_modules files.

## Workflow

```bash
claude --worktree
vepo status
vepo compose claude-a claude-b --as combined
vepo queue combined -- npm test
```

This checks the combination and leaves the Delta in place. Automatic queue publication is unavailable because the check cannot establish which source tree ran.

## Opening a pull request from a Slot

An agent in a Slot cannot commit or push, and does not need to. `vepo export` writes the Git branch objects on the host without a working tree, then pushes and opens the PR with the GitHub CLI:

```bash
vepo export feat-auth --pr --title "Fix token expiry" --body-file pr.md   # branch defaults to vepo/feat-auth
```

Run it from the Slot directory; `VEPO_LEASE_SOCK` routes it through the host-side lease daemon, which also lifts pending Slot edits first. Re-running after more edits fast-forwards the branch and prints the existing PR URL. From a Slot, exports to the host's checked-out branch or the remote's default branch, and `--force` on a branch vepo did not create, are refused; run those from the host shell. `--remote` must be a configured remote name. Other flags: `--base`, `--draft`, `--remote`, `--branch`, `--force` (overwrite a diverged remote branch), `--json`. Needs `gh` on `PATH` (or `VEPO_GH_BIN`) authenticated on the host. If the remote is not GitHub or `gh` is unusable, the branch is still pushed and the command exits non-zero. MCP agents call `vepo_export` with `pr: true`.
