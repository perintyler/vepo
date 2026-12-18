# Self-integrating Vepo sessions

This opt-in MCP experiment checks combinations of saved Deltas while their authors keep working. All contributors must share the **same MCP process** for automatic scheduling, coalescing and reuse. Other sessions' saved changes are observed at the next participating tool call. Ordinary `vepo mcp` leaves integration off.

## Try it locally

Build a clean Vepo checkout with Python 3.11+, Git and Rust installed. The three tests create disposable repositories and make real tool calls. Use a host that supports Vepo private verification.

```sh
cargo build --locked -p vepo-cli
binary="$PWD/target/debug/vepo"
python3 -IB examples/integration/oracle.py "$binary"
python3 -IB examples/integration/motion.py "$binary"
python3 -IB examples/integration/restart.py "$binary"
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

Adapt the executable and dependencies to the environment. One name per group forms an ordered combination. Different groups are required together. Names within a group are alternatives. Limit plans to 32 groups, 16 combinations and 64 KiB. Use distinct saved Delta names on one base in one repository. Missing and empty roles do not produce work.

Use guarded `vepo_edit` or `vepo_batch_edit` and `vepo_read` with explicit participating names. A read using the session’s default participating Delta can also trigger work. The result includes `integration.candidates` in both text and structured content. The worker composes and, if necessary, rebases pinned inputs on a descendant target. It never rebases an author ref. Each row identifies the ordered authors, full saved IDs, observed target and execution profile. Conflicts, incompatible bases and unknown inputs cannot pass. A zero-operation result means no remaining changes. Diagnostics never authorize publication. A derived ID is not a durable Git branch or a permanent GC root.

Ordinary `vepo_status` observes without starting more work. At handoff, use `vepo_status` with `{"wait_for_integration":true}` to wait for the outstanding batch to finish or be superseded. Other calls remain usable. Inspect the returned IDs and statuses because a newer batch can already be pending. No polling is necessary for a stable batch. Requests use the locally observed target, without a network fetch.

## Scope

The connection retains only current entries. One worker executes a check at a time, separate from foreground tool dispatch. Superseded work can finish but cannot update the replacement entry. An idle connection has no timer. Closing the connection may wait for an active command. Set command deadlines in your trusted runner. After interruption, restart with the plan and read a participating name to reconstruct current work.

Keep external dependencies stable and declare relevant immutable files in `inputs`. The command, executable, declared files, dependency keys and configuration are fingerprinted. Keep PATH, host tools and indirect dependencies fixed, including optional Git merge helpers such as mergiraf. Sampling cannot detect a mutation restored between observations. Arbitrary ambient environment changes and installed package contents are not sealed. There is no cross-session verification cache. This implementation uses the native private diagnostic backend. It does not require Linux Live or implement a virtual filesystem.
