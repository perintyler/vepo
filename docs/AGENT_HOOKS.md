# Agent Integration & Hook Examples (Claude Code / Codex)

Wire `vepo` into Claude Code or Codex via MCP so agents read, edit (with optimistic `expected_digest` concurrency), verify, and compose Deltas without ever dirtying your host working tree.

## 1. MCP Server Registration

### Claude Code (`.mcp.json`)
```json
{
  "mcpServers": {
    "vepo": {
      "command": "/path/to/vepo",
      "args": ["mcp"]
    }
  }
}
```

### Codex (`~/.codex/config.toml`)
```toml
[mcp_servers.vepo]
command = "/path/to/vepo"
args = ["mcp"]
```

## 2. Recommended Read–Edit–Verify Agent Loop
1. Create an isolated Delta anchored at `origin/main` (without switching host `HEAD`):
   `vepo_delta_create({ "name": "feat-auth", "base": "origin/main" })`
2. Read a file and capture its BLAKE3 `digest`:
   `vepo_read({ "delta": "feat-auth", "path": "src/auth.ts" })`
3. Submit edits with `expected_digest` (rejects stale writes with `STALE_READ` if another agent edited the file):
   `vepo_edit({ "delta": "feat-auth", "path": "src/auth.ts", "replace": "...", "with": "...", "expected_digest": "<digest>" })`
4. Verify in an isolated checkout (fails fast before running tests if conflicts exist):
   `vepo_verify({ "deltas": ["feat-auth"], "command": ["pnpm", "test"] })`
5. Human 5-minute preview from your normal terminal:
   `vepo try feat-auth`
