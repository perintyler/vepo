# Self-integrating Vepo sessions

This opt-in MCP experiment checks combinations of saved Deltas while their authors keep working. Contributors can share a single stdio connection or use independent Unix socket connections to one foreground session. By default, other sessions' saved changes are observed at the next participating tool call. A trusted plan can also opt into background checks on external saves. Ordinary `vepo mcp` leaves integration off.

## Try it locally

Build a clean Vepo checkout with Python 3.11+, Git and Rust installed. The tests create disposable repositories and make real tool calls. Use a host that supports Vepo private verification.

```sh
cargo build --locked -p vepo-cli
binary="$PWD/target/debug/vepo"
python3 -IB examples/integration/oracle.py "$binary"
python3 -IB examples/integration/external.py "$binary"
python3 -IB examples/integration/feedback.py "$binary"
python3 -B examples/integration/isolation.py "$binary"
python3 -B examples/integration/selected.py "$binary"
python3 -B examples/integration/isolation_freshness.py "$binary"
python3 -IB examples/integration/motion.py "$binary"
python3 -IB examples/integration/motion.py "$binary" --fixed
python3 -IB examples/integration/restart.py "$binary"
# Unix socket tests
python3 -IB examples/integration/clients.py "$binary"
python3 -IB examples/integration/owner_crash.py "$binary"
```

- The oracle combines two alternatives in each of two groups. It expects one deliberately failing combination, verifies the actual bytes and executable bits and changes one author. Only that author's two combinations should run again.
- The motion test holds checks open during edits, advances a local Git target, and tests competing results, conflicts, changed dependencies and work already on the target.
- The restart test stops the server after a pass. A new process must recheck the saved revision. Changed input bytes and command arguments must invalidate reuse.

## Set up a trusted session

Launch `vepo mcp --integrate /absolute/path/plan.json` in an initialized repository. Use an operator-controlled plan outside the repository. Anyone able to edit the selected code can affect what the configured command runs. Use only trusted code and an appropriate isolated environment. A private checkout provides write isolation, not a security boundary.

```json
{
  "target_ref": "refs/remotes/origin/main",
  "groups": [["parser-a", "parser-b"], ["api"], ["tests"]],
  "command": ["/usr/bin/python3", "-B", "-m", "unittest", "discover"],
  "inputs": ["/absolute/path/to/trusted-toolchain-manifest"]
}
```

Adapt the executable and dependencies to the environment. One name per group forms an ordered combination. Different groups are required together. Names within a group are alternatives. Limit plans to 32 groups and 64 KiB. Private commands allow 16 combinations. Compute plans allow 32. Use distinct saved Delta names on one base in one repository. Missing and empty roles do not produce work.

For diagnostic exploration against a fixed commit, replace the plan’s `target_ref` field with `target_oid` and the full lowercase commit ID from `git rev-parse --verify HEAD^{commit}`. Supply exactly one field. Vepo authenticates the local commit and root tree on each observation without resolving a branch. An unavailable object, abbreviation, revision expression or tag object cannot serve as the pin. Keep the commit reachable during the session.

A fixed matrix reports `integration.target_ref` as null and `integration.target_oid` as the pin. Ordinary status can describe a different live branch in its top-level fields. Branch movement leaves the matrix unchanged. Author and execution input changes still invalidate checks. Before publication, verify against the current intended branch through the normal release workflow.

Use guarded `vepo_edit` or `vepo_batch_edit` and `vepo_read` with explicit participating names. A read using the session’s default participating Delta can also trigger work. The result includes `integration.candidates` in both text and structured content. The worker composes and, if necessary, rebases pinned inputs on a descendant target. It never rebases an author ref. Each row identifies the ordered authors, full saved IDs, observed target and execution profile. Conflicts, incompatible bases and unknown inputs cannot pass. A zero-operation result means no remaining changes. Diagnostics never authorize publication. A derived ID is not a durable Git branch or a permanent GC root.

Ordinary `vepo_status` observes without starting more work. At handoff, use `vepo_status` with `{"wait_for_integration":true}` to wait for the outstanding batch to finish or be superseded. Other calls remain usable. Inspect the returned IDs and statuses because a newer batch can already be pending. No polling is necessary for a stable batch. Requests use the locally observed target, without a network fetch.

To wait for the plan without computing repository status, call `vepo_status` with `{"wait_for_integration":true,"integration_only":true}`. This requires an integrating server. Omit `summary` and `target_ref`. The response contains only `integration`, with the same candidate rows and exact author, Git target and checker freshness rules. A superseding edit can still leave a replacement pending. This option does not expose author feedback. Use a participating read for that. Older servers may ignore unknown fields, so verify the response shape when measuring performance.

## Reuse checks across revisions

On macOS and Linux, use `selected_compute` for trusted, deterministic steps. This plan checks shell syntax. Editing only the documentation can reuse the successful step while producing a new candidate and build ID.

```json
{
  "target_ref": "refs/heads/main",
  "groups": [["script"], ["docs"]],
  "trusted_selected": true,
  "selected_compute": {
    "steps": [{
      "name": "syntax",
      "command": ["/bin/sh", "-n", "test.sh"],
      "inputs": {"PathPrefixes": ["test.sh"]}
    }]
  }
}
```

To check independent combinations concurrently, set `"selected_jobs": 2` at the top level. The default is one combination at a time. Choose an integer from 1 through 4 based on memory and CPU headroom. Each worker runs one step at a time, and a tool such as a compiler may start its own processes. Keep concurrent checks independent of shared mutable files and ports. New work starts with combinations that cover different author revisions when possible. Already queued work keeps its priority. The candidate list stays in plan order even when checks finish out of order.

Each step gets its selected files and declared dependency artifacts. Use `PathPrefixes` or `Globs` to narrow the default `FullTree`. Declare producer `outputs` and list producers by name in consumer `deps`. Inspect `execution` and `steps` on full candidate rows. [The runnable example](selected.py) checks reuse after a docs edit, a rebuild whose output stays identical, a failure and a repair.

Run `vepo stats --repo-only --json` to inspect `integration.steps`. Vepo sums observed step statuses across recorded integration attempts. Reading the same result again adds no steps. The first example session runs six candidates and records seven executions (including failed checks), four cache hits and one early cutoff. The counters also distinguish batch hits, concurrent requests sharing one execution and steps skipped after a dependency failed. The second session supersedes a running check and confirms both executions count while only the current result reaches the author. These counters do not estimate time saved.

**Trust requirement.** Native steps can read the host and follow symlinks outside the workspace. Use only trusted authors and commands. Keep symlink targets, indirect tools, libraries and other ambient inputs fixed for the lifetime of cached results, including across MCP restarts. Declare additional executables in `toolchain.binaries` using absolute paths. Set `cacheable` to `false` for steps that cannot safely reuse results. Listing external files in the top-level `inputs` disables step caching throughout the plan. Neither option forces a new check on every read of a completed candidate.

## Reduce response size

Set `"compact_reports": true` in the trusted plan to omit repeated build metadata from the candidate list. Use `names` and `ids` together in order. Match the target and profile before using any completed result. A pending row may lack a build ID or exit code. Diagnostic results cannot authorize publication. Omit this option when inspecting complete build inputs.

This setting controls candidate fields. The `integration_only` request option independently avoids computing full repository status. To measure both, run the following from the repository root, then repeat without `--compact-reports`.

```sh
python3 -IB scripts/bench_integration_feedback.py --vepo "$binary" --rounds 4 \
  --integration-only --advance-author --compact-reports
```

Compare `session_request_bytes` and `session_response_bytes` across matching arms. The session totals include warmup and the final audit. Per-event sizes cover the timed controller calls only. These are JSON-RPC byte counts. Measuring agent tokens or cost requires separate model usage records.

## Watch external saves

Set `"watch_refs": true` in the plan to start checking complete selections at startup and after external saves, including a Slot sync. This authorizes the configured command to run without a client request. Only use this option when you trust **all** writers of the selected refs. Unsaved Slot changes are invisible.

The session samples the named Delta IDs every 0.5 to 4 seconds, backing off while idle. Edits between samples can be skipped. A changed selection triggers a full observation of saved heads, target and execution profile, followed by the usual freshness checks around execution. An unrelated ref edit does not trigger work. Target or tool changes alone are observed on a participating call. An explicit participating read or edit can retry an inconclusive result.

With watching enabled, `vepo_status` with `{"wait_for_integration":true}` requests a fresh observation immediately and waits for the matching batch or supersession. Inspect the returned IDs before acting. A plain status call still schedules nothing. Watching respects the same worker limit as foreground requests.

## Get failure details while editing

On a participating read or edit, inspect `integration.feedback`. Each failure matches the requested Delta name and the full saved ID returned by that call. Match the ordered `names` and `ids`, `target`, `profile`, candidate `delta_id` and `build_id` to the check before acting. An empty list can mean a check is pending. Check each row in `integration.candidates` for its status.

A trusted checker can share one diagnostic by writing a line such as `VEPO_FEEDBACK: parser rejected an empty argument` to stderr and exiting with a failure. Vepo takes the first line beginning with `VEPO_FEEDBACK: ` (including the space), trims the message and limits it to 1,024 UTF-8 bytes. A missing or blank message yields the exit code instead. Integration feedback omits stdout and unmarked stderr. Keep secrets out of marked lines. Any trusted client can request a participating Delta by name.

## Isolate failing combinations

Before enabling isolation, replace the example’s plain `unittest` command with a trusted checker that reserves exit 1 for assertion failures. For example, a missing fixture in `setUp` also makes `unittest` exit 1. Have the checker return 2 for setup errors, including runs that also have failed assertions. Then add `"isolate_budget": 7` to the plan. The limit is an integer from 1 to 256 per failing combination, including attempts that cannot run. With three groups, seven attempts cover the base, three single changes and three pairs. If both parser alternatives fail, the plan can spend up to 14 extra attempts. Omit the field to disable the search.

Use 2–16 groups and a trusted, repeatable private `command` that exits 0 on success and 1 only for an assertion failure. Keep dependencies stable and avoid external side effects. The worker reuses the full failure once and starts with the base. Changed inputs, detected setup or compile errors and other exit codes cannot establish a failure. Checks with duplicate revision IDs or a rebase skip isolation. Compute plans cannot enable it.

Look for `isolation.minimal_failures` on the failed row in `integration.candidates` or in matching `integration.feedback`. Each listed group failed while every proper subset passed. When `isolation.complete` is false, other failing groups may remain undiscovered. To keep feedback small on every read, automatic integration omits `isolation.observations` and retains all other isolation fields. For full observations, run `vepo_verify` explicitly with the pinned IDs, command and budget. This runs a new check. Neither report includes raw subset output. Recheck the saved IDs, target and profile before acting. Superseded checks can still finish and affect external services even though their results cannot replace newer work.

## Independent local clients on Unix

In an unbound repository, run the owner with a short path in a dedicated private directory. Keep its standard input open while clients work.

```sh
session="$(mktemp -d /tmp/vp.XXXXXXXX)"
printf '%s\n' "$session/mcp"
vepo mcp --integrate /absolute/path/plan.json --listen "$session/mcp"
rmdir "$session"
```

Wait for `READY`, then connect each trusted client directly to the printed Unix socket. Send one newline-delimited MCP JSON-RPC message per line. Clients need Unix stream support. Each connection has its own request IDs and cancellations. Up to 16 clients share one automatic checker. Explicit run and verify tools are separate. Each MCP connection accepts up to 16 outstanding background requests, including waits and explicit checks. If a request returns JSON-RPC error `-32000` for capacity, let a pending request finish before retrying. Ordinary reads and cancellation stay available. The socket grants the same capabilities as stdio to everyone with access. Use explicit Delta names and guarded edits. This is a cooperative environment, with no per-author access controls.

A third client can ask for `vepo_status` with `wait_for_integration` even if it has never requested a check. An editor remains free to save. Inspect the ordered names, IDs, verifier pins, target, profile and status on each row before using the result. Current results hold temporary pins. Name a candidate you need to keep beyond replacement or session exit.

Close owner stdin for normal shutdown. A separate guardian handles unexpected owner death and removes its private job tree. It signals the listener process group, including ordinary foreground children. Use trusted commands that stay in that group. Daemonized descendants, external writes, machine loss and simultaneous loss of the guardian are outside this guarantee. Previously saved author work survives. After restart, a participating read or edit starts fresh checks in the default mode. Do not replace the socket while the owner runs.

## Scope

The session retains only current entries. Checks run separately from foreground tool dispatch. Each session evaluates one candidate at a time unless a trusted selected plan requests more workers. Superseded work can finish but cannot update the replacement entry. An idle session without `watch_refs` has no timer. Closing a socket client leaves the shared check running. Closing the stdio session may wait for all active commands. Set command deadlines in your trusted runner. After interruption, restart with the plan and read a participating name to reconstruct current work.

Private checks use a fresh scratch directory and do not inject Compose or Wrangler overrides from the host checkout. Plan any required port isolation explicitly. If a workspace might silently use a cached package installation, automatic integration can return unknown. Provide a stable installation and verify the exact dependency inputs before relying on the result.

Keep external dependencies stable and declare relevant immutable files in `inputs`. The command, executable, declared files, dependency keys and configuration are fingerprinted. Keep PATH, host tools and indirect dependencies fixed, including optional Git merge helpers such as mergiraf. Sampling cannot detect a mutation restored between observations. Arbitrary ambient environment changes and installed package contents are not sealed. The session keeps candidate verdicts in memory. Compute plans can reuse successful step results across sessions.
