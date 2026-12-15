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

## Staying in the Slot

The `vepo mcp` server sends the following in its `initialize` `instructions` (Claude Code shows it to the model; Codex gets the same text from its shim), defined once in `crates/vepo-project/src/slot_guidance.rs`:

> You are working in a vepo Slot (<slot dir>, Delta <delta>), an isolated checkout with warm builds. Build, test and check here; if the repo defines check_cmd, run `vepo check`. Do not cd to the primary checkout and do not create git worktrees. Do not run git commit or git push in the Slot: open the PR with `vepo export <delta> --push --pr --title <t> --body <b>` (or the MCP vepo_export tool with push and pr). Keep recovery and scratch data outside the Slot pool (under ~/.vepo). Prefer vepo MCP tools (vepo_grep, vepo_find_files, vepo_context, vepo_find_symbol, vepo_read) for fast indexed repo search and symbol/outline reads; fall back to rg for untracked/node_modules files.

## Workflow

```bash
claude --worktree
vepo status
vepo compose claude-a claude-b --as combined
vepo queue --land --delete combined -- npm test
```
