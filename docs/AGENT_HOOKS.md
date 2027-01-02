# Agent Integration & Hook Examples (Claude Code / Codex)

Wire `vepo` into Claude Code or Codex via MCP so agents read, edit (with optimistic `expected_digest` concurrency), verify, and compose Deltas without ever dirtying your host working tree.

## Start several writers from one revision

Give each writer a different name. For a new seed, capture its full Delta ID at creation with `jq` and guard the fork with it. For an existing seed, skip the first line and use its last observed full Delta ID.

```sh
seed_id=$(vepo new seed --json | jq -er .delta_id) || exit 1
vepo fork seed parser-a parser-b tests --expected-delta-id "$seed_id" --json
```

The equivalent MCP request uses `vepo_delta` with `action: "create"`, `from: "seed"`, `names: ["parser-a", "parser-b", "tests"]` and `expected_delta_id` set to the full ID. You can also fork directly from an immutable ID.

Vepo creates all names in one transaction. A stale source, invalid name, duplicate or occupied destination leaves every destination unchanged. Omit `force` for grouped or guarded forks. The response contains `from`, `names` and the shared starting `delta_id`. Pass that ID to each writer as the expected revision for its first edit. After the edit, use the new ID returned for that writer. If the fork response is interrupted, inspect each destination’s log before retrying.

## Integrating parallel work

When the task calls for combining work, use `vepo_delta_list` to find the intended inputs and check their `base_oid`. Inspect each diff. A shared base alone does not imply that two tasks belong together.

1. Call `vepo_compose` with the selected Delta IDs and omit `as_ref`. This creates a candidate without moving any named ref.
2. Inspect `clean` and `conflicts`. Resolve overlaps before publishing. A clean result still needs tests.
3. Pass the returned `delta_id` as the only element of `vepo_verify.deltas` with the project's test command. Use immutable IDs so a concurrent edit cannot change the candidate during review.
4. If publication is authorized, fork the verified ID with `vepo_delta_create({name, from: delta_id})` and export the new ref. Leave unrelated Deltas alone.

For Git-first workflows, `vepo setup merge-driver` installs the existing driver for the current repository. This is optional.

## Comparing edits in Codex Code Mode

[The example cell](../examples/codex/code-mode.js) tries two query encoders and two decoders. It checks all four combinations. A form encoder sends a space as `+`, so the literal decoder fails one round trip. The other three checks should pass.

Run the cell against a disposable repository with Git, Node 18+ and a local Vepo build.

```sh
cargo build --locked -p vepo-cli
node examples/codex/replay.mjs target/debug/vepo
```

The replay runs the same JavaScript twice through real MCP stdio. It serializes the individual calls first, then allows independent work to overlap. It compares projected file digests and verdicts across the two runs. Fresh repositories have different revision IDs. The adapter models one model round trip per separate call versus one per cell. It counts UTF-8 bytes of JSON results visible to the model. Elapsed time excludes fixture setup, initialization and model latency. The stale write is an intentional probe. The example performs no automatic retries.

When adapting the cell to a project, choose fresh names and read the fork's full ID. Use `structuredContent` for object results and check `isError`. Pass the read's `delta_id` as `expected_delta_id` on every edit or batch, including retries. On `STALE_READ`, inspect the current revision before changing the guard. Unguarded edits remain supported for older clients.

With a running Linux `vepo team watch`, add `submit: true` to a guarded edit of an assigned role. The edit saves first. If `submission.status` is `error`, keep the returned `delta_id`. Check `vepo_team_status({})` in case the watcher accepted the request before the connection broke. If `selected[delta]` differs, call `vepo_team_submit({delta, delta_id})` with the saved ID. The watcher rejects superseded role heads.

Composition returns ordered `pinned_delta_ids` and a `delta_id`. A fresh `as_ref` keeps the result reachable, including a conflicted result for resolution. On `ref_exists` the existing name stays unchanged. Unnamed previews can be garbage collected.

Only `status: "passed"` counts as a successful diagnostic. Both `vepo_verify` and `vepo_check` report `failed`, `conflicts`, `stale`, `mutated`, `cancelled` or `error` otherwise. An in-flight cancellation discards the outcome after the child exits and cleanup completes. Vepo resolves the entire list of inputs in one database snapshot before execution and checks it against a fresh snapshot at completion. A different selection or changed configuration at completion makes the result stale. A name that moves away and back between snapshots can still pass. Compare pinned IDs against your current selections before using results.

The BLAKE3 `build_id` covers `build_inputs`, including the source IDs, tool, label, server binary, arguments, configuration and projected file manifest when available. These diagnostics cannot authorize publication. External tools, installed dependencies, per-Slot values and ambient environment remain unsealed. Host files synced into the projection can subsequently change. A check compares its original projected inputs at exit and cannot detect temporary changes that were restored. Rerun when inputs may have changed.

### Isolate a failing combination

Pass the individual revisions to `vepo_verify` so Vepo can test subsets. Use 2–16 distinct, conflict-free revisions from one repository and base commit. Choose a trusted, repeatable command that exits 0 on success and 1 on assertion failure.

```js
vepo_verify({ deltas: ["encoder", "decoder"], command: ["sh", "check-roundtrip.sh"], isolate_budget: 3 })
```

If the pair fails, three extra attempts cover the base and both individual changes. If all three pass, `isolation.minimal_failures` contains `["encoder", "decoder"]` as a group. Check `isolation.complete` before treating the list as exhaustive. A passing pair costs one check. The budget accepts integers from 1 to 256 and cannot be combined with `virtual_compute`.

## 1. MCP Server Registration

The fastest way to register `vepo mcp` (plus hooks) is via `vepo setup`:

```bash
vepo setup claude          # registers hooks + .mcp.json
vepo setup codex --global  # registers shim + hooks + ~/.codex/config.toml
```

Global `vepo mcp` starts in lazy read-only mode and auto-discovers the active slot via `.vepo-slot-meta` when invoked inside a leased slot. Starting it and calling its read and search tools (`vepo_read`, `vepo_grep`, `vepo_find_files`, `vepo_status`, `vepo_delta_list` and the like) never creates `.vepo/` in a checkout that has not opted in. Its tools that write or run (for example `vepo_delta_create`, `vepo_edit`, `vepo_batch_edit`, `vepo_splice`, `vepo_compose`, `vepo_run`, `vepo_verify`) create the store in that checkout on first use.

A store belongs to one checkout. When the server runs in a linked Git worktree (`git worktree add`) that has no store while its main checkout has one, `vepo_delta_list` and `vepo_status` return a `note` that names the main checkout and `vepo -C <main> mcp`, and "not found" errors carry the same text; that checkout's Deltas are not visible from the worktree. A write tool called there creates a separate store in the worktree.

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

When it runs in a Slot (`VEPO_SLOT_DIR` or a discovered `.vepo-slot-meta`), `vepo mcp` also returns the Slot guidance (stay in the Slot, no `git commit`/`git push` there, open the PR with `vepo export <delta> --push --pr` or `vepo_export`) in its `initialize` `instructions`; see [CODEX.md](CODEX.md#staying-in-the-slot). A `vepo` or `vepo mcp` process (or the `rg` shim) that holds a lease but runs with its cwd outside `VEPO_SLOT_DIR` records a `slot_bypass` metrics event (once per process, no paths; disabled by `VEPO_EVENTS=off`) and, with `VEPO_DEBUG` set, prints a debug line. Only env-based leases (`VEPO_LEASE_SOCK` set, as in the Codex shim) are detected by `vepo` and `vepo mcp`; zero-env `.vepo-slot-meta` flows (Claude Code, Cursor) are only seen by the `rg` shim. Host-side commands (`slot`, `lease`, `stats`, `setup`, `gc`, `cache-prune`, `seed-target`, `help-all`, `merge-driver`) and `vepo mcp` started in the Slot's host repo never count.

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
