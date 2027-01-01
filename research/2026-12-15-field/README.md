# Vepo field preview

For the updated opt-in build and independent review, see [Dogfooding results and launchers](dogfood/README.md).

15 December 2026 · [Benchmarks](FINDINGS.md) · [Verification](VERIFICATION.md) · [Delta pins](pins.json) · [Changed-file checksums](manifest.sha256)

The development build is local to this Mac. The **field-preview** Delta is based on `59db1975f0b922815fa87b4bea393d7df8cee01b`. Its full ID is `284e409240088ba4d9507400e86675457100202f96b6dcc5d1adb85165df047b`. It contains the five engineering experiments, the recovery and watcher fixes, MCP access and the two new advisory tools. No research scripts belong to that Delta.

The existing default binary and the preview both report the same Git revision and a dirty build. Check the executable path, the digest or `interactions --help` to distinguish them. Default editor sessions still use the existing server. This preview has debug assertions enabled.

## Use the preview for one session

Start in a disposable Vepo repository with a fresh lease. A server or lease that was already running will keep its original executable. The directory command below is scoped to a subshell.

```sh
(
  export P="$HOME/.local/opt/vepo-preview/284e40924008"
  export VEPO_BIN="$P/bin/vepo"
  export PATH="$P/bin:$PATH"
  export NODE_PATH="$HOME/.cache/vepo/experiment-deps/node_modules"
  vepo interactions --help
  vepo status
)
```

For an opt-in MCP client, use `$HOME/.local/opt/vepo-preview/284e40924008/bin/vepo` with the `mcp` argument and the repository as its working directory. Use the expanded absolute path when the client does not expand shell variables. Reconnect that client and check its tool list. Start with a separate repo because Slots are shared by a repo and a lease started by this build uses the new sync behavior. Finish pending recovery with this build before switching binaries.

## Features and limits

| Capability | What to expect |
|---|---|
| Slot sync | Native leases on macOS and Linux plan from previous, working and incoming entries. The filesystem is probed for case and Unicode aliases. The planner guards staged entries, symlink ancestors, ignored files, reserved paths and concurrent edits. A durable intent precedes atomic leaf replacements. Restart checks the original Slot, pinned ref, staged backups and file identities. |
| Recovery | After interruption, reopen the same lease with the preview. A moved destination, changed pair, unresolved index conflict or unsupported atomic operation stops recovery. Leave staging and the journal intact if this happens. Resolve the work before continuing. File/directory swaps and virtual Slot retargets require a separate path or reopen. Cold projection and every other writer have not been converted. |
| Interactions | `vepo_interactions` checks base, A, B and A+B twice on immutable IDs using one trusted verbose pytest case from a third Delta. Every request runs eight checks. Missing evidence or inconsistent outcomes return unknown. Logs and `vepo_observations` support follow-up. Nothing runs when a client merely connects. |
| Observations | Use `--record` for CLI interactions, `record: true` for MCP interactions, or `VEPO_RECORD_OBSERVATIONS=1` for the adapters. `vepo observations --delta FULL_DELTA_ID --json` reads history. Adapter records store pins, kind, status and a digest. Local CLI logs and proposals may contain source. No recorded outcome can authorize skipping verification or applying an edit. |
| Queue rescue | `vepo queue A B C --rescue --max-checks 5 --json -- <command>` tries to propose a larger passing subset. The ordinary decision remains authoritative. The budget includes replay and confirmation. The command can decline to propose anything. |
| Type preview | The Node adapter compares four views using TypeScript 5.9.3 and an explicit closed list of project files. It cannot establish runtime compatibility. |
| Live refactoring | For a direct TypeScript provider rename plus a new sibling importer, propose the missing named import update and type-check the result. No author edits. |
| Review routing | Route a reviewed Python file to exactly two retained parents when every changed function body has a unique owner and matches its original context. The adapter checks byte ranges and the reviewed file. It never applies a patch or claims that a future full recomposition is correct. |

From a shell with the variables above, substitute the actual Delta names and paths.

```sh
vepo interactions left right --test-from tests --record --json -- python3 -m pytest -v tests/test_api.py::test_api
node "$P/tools/type-preview/preview.cjs" left right app/tsconfig.json
node "$P/tools/live-refactor/rename.cjs" rename sibling api.ts lookup find app/tsconfig.json
python3 -B "$P/tools/review-routing/route.py" left right combined shop.py /tmp/reviewed.py
```

The two MCP tools can be called with the following example arguments. Test execution and recording each require explicit choices.

```json
{
  "vepo_interactions": {
    "deltas": ["left", "right"],
    "test_from": "tests",
    "command": ["python3", "-m", "pytest", "-v", "tests/test_api.py::test_api"],
    "record": true
  },
  "vepo_observations": {"limit": 10}
}
```

## Shipping decision

Keep the preview opt-in pending review and real sessions by independent agents. Match the observed results to the final committed tree in CI before releasing. Watch for unexpected refusals, incomplete cleanup, index or mode drift, edits written through already-open file descriptors, and delayed watcher events. The crash tests exercise a process exit during leaf replacement. Power loss and every possible interleaving remain unverified.

The [historical study](FINDINGS.md) found no execution-count advantage over Git restricted to source files. Keep automatic check reuse disabled. Check selection based on recorded history will need prospective trials with multiple failures and independent projects.

