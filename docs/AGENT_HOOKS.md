# Agent Integration & Hook Examples (Claude Code / Codex)

Wire `vepo` into Claude Code or Codex via MCP so agents read, edit (with optimistic `expected_digest` concurrency), verify, and compose Deltas without ever dirtying your host working tree.

## Integrating parallel work

When the task calls for combining work, use `vepo_delta_list` to find the intended inputs and check their `base_oid`. Inspect each diff. A shared base alone does not imply that two tasks belong together.

1. Call `vepo_compose` with the selected Delta IDs and omit `as_ref`. This creates a candidate without moving any named ref.
2. Inspect `clean` and `conflicts`. Resolve overlaps before publishing. A clean result still needs tests.
3. Run `vepo_verify` on the same IDs with the project's test command. Use immutable IDs so a concurrent edit cannot change the candidate during review.
4. If publication is authorized, name the verified combination with a fresh `as_ref` or export the candidate ID. Leave unrelated Deltas alone.

For Git-first workflows, `vepo setup merge-driver` installs the existing driver for the current repository. This is optional.

## 1. MCP Server Registration

The fastest way to register `vepo mcp` (plus hooks) is via `vepo setup`:

```bash
vepo setup claude          # registers hooks + .mcp.json
vepo setup codex --global  # registers shim + hooks + ~/.codex/config.toml
```

Global `vepo mcp` runs in lazy read-only mode (it never creates `.vepo/` in non-opted-in repos) and auto-discovers the active slot via `.vepo-slot-meta` when invoked inside a leased slot.

Or register manually:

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

When it runs in a Slot (`VEPO_SLOT_DIR` or a discovered `.vepo-slot-meta`), `vepo mcp` also returns the Slot guidance (stay in the Slot, no `git commit`/`git push` there, open the PR with `vepo export <delta> --push --pr` or `vepo_export`) in its `initialize` `instructions`; see [CODEX.md](CODEX.md#staying-in-the-slot). A `vepo` or `vepo mcp` process (or the `rg` shim) that holds a lease but runs with its cwd outside `VEPO_SLOT_DIR` records a `slot_bypass` metrics event (once per process, no paths; disabled by `VEPO_EVENTS=off`) and, with `VEPO_DEBUG` set, prints a debug line. Only env-based leases (`VEPO_LEASE_SOCK` set, as in the Codex shim) are detected by `vepo` and `vepo mcp`; zero-env `.vepo-slot-meta` flows (Claude Code, Cursor) are only seen by the `rg` shim. Host-side commands (`slot`, `lease`, `stats`, `setup`, `gc`, `cache-prune`, `help-all`, `merge-driver`) and `vepo mcp` started in the Slot's host repo never count.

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
   (`vepo try` and `vepo serve` run the command in its own process group and kill the whole group when they exit, on SIGTERM/SIGINT/SIGHUP, and, through a watchdog process, even when they are SIGKILLed. A terminal stdin is replaced by `/dev/null` for the command.)
