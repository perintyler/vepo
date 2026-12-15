# Using `vepo` with Claude Code (`WorktreeCreate` / `WorktreeRemove`)

Claude Code's `--worktree` flag and `isolation: "worktree"` subagents support custom workspace backends via `WorktreeCreate` and `WorktreeRemove` hooks. Wiring them to `vepo slot` lets Claude Code use its **native** `Read`, `Edit`, and `Bash` tools inside warm, dependency-ready slots—with zero `pnpm install` delay and AST-level semantic composition afterward.

## Setup

Run one command inside your repository to wire `WorktreeCreate` / `WorktreeRemove` hooks and register the lazy read-only `vepo` MCP server:

```bash
vepo init
vepo setup claude
vepo doctor
```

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

## Workflow

```bash
claude --worktree
vepo status
vepo compose claude-a claude-b --as combined
vepo queue --land --delete combined -- npm test
```

## Opening a pull request from a Slot

An agent in a Slot cannot commit or push, and does not need to. `vepo export` writes the Git branch objects on the host without a working tree, then pushes and opens the PR with the GitHub CLI:

```bash
vepo export feat-auth --pr --title "Fix token expiry" --body-file pr.md   # branch defaults to vepo/feat-auth
```

Run it from the Slot directory; `VEPO_LEASE_SOCK` routes it through the host-side lease daemon, which also lifts pending Slot edits first. Re-running after more edits fast-forwards the branch and prints the existing PR URL. From a Slot, exports to the host's checked-out branch or the remote's default branch, and `--force` on a branch vepo did not create, are refused; run those from the host shell. `--remote` must be a configured remote name. Other flags: `--base`, `--draft`, `--remote`, `--branch`, `--force` (overwrite a diverged remote branch), `--json`. Needs `gh` on `PATH` (or `VEPO_GH_BIN`) authenticated on the host. If the remote is not GitHub or `gh` is unusable, the branch is still pushed and the command exits non-zero. MCP agents call `vepo_export` with `pr: true`.
