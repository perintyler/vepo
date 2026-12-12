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
