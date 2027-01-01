# Dogfooding the Vepo preview

15 December 2026 · [Original preview](../README.md) · [Benchmark findings](../FINDINGS.md) · [Source manifest](manifest.sha256)

## Which build to run

The new local Delta **field-dogfood** is `49540027baaaf71e3ea1996dfd621f438646491515510da4ceaa88e6286427f7`. Its Git base is `15ebb92ba56c9d01e5b521f6b39f5fab19a11d52`. This includes the upstream index-stat and Linux source-mtime changes. The previous **field-preview** remains available at `284e40924008`.

Use `vepo-preview` for individual CLI operations. Use `vepo-codex-preview TASK` from a Vepo repository for a fresh Codex Slot with the preview executable and MCP server. The launcher accepts the same arguments as `vepo-codex`. A new task starts at local HEAD by default. Choose an explicit base to work on another revision.

```sh
vepo-preview interactions --help
vepo-codex-preview trial-review --base origin/main
```

Choose a fresh task name. Use a disposable repository for the first trials. Existing leases run the executable that created them. Remove or recover them with the same build. The preview is a development build with debug assertions and shares the repo's Vepo store. The normal `vepo` and `codex` executables and the global MCP configuration were left in place. The launcher scopes its command override to the new process. No automatic test skipping, background compatibility checks or automatic landing were enabled.

The preview installation is `~/.local/opt/vepo-preview/49540027baaa`. Binary SHA-256 is `8e0783bf7071231cbbe96a35378741a14d297ae1f91e620273911f37597e209e`. The three language tools live under its `tools/` directory. See the [original guide](../README.md) for tool arguments, replacing its prefix with the new one.

## Trial design

Three independent agents reviewed the pinned original preview in a disposable repository, each using its own Delta and Slot. They wrote tests, synced them, and checked their saved changes. The agent Deltas composed without conflicts. [Local trial IDs](trial-pins.json) identify the inputs and [lease records](leases.txt) show the simultaneous Slots. Terminal cleanup initially killed short-lived lease daemons. Keeping the owner process alive for the duration of the trial stabilized the leases.

The original and corrected runs use the same reviewer cases. The review looked at correctness in selected workloads. It does not measure agent throughput, time saved or compatibility across arbitrary projects.

## Review outcomes

| Finding | What changed | Verification |
|---|---|---|
| A staged file could conflict with a new directory or a staged child could be blocked by a replacement file. | Guard exact names, ancestors and descendants before any writes and again on recovery. Match whole path components. | [Original failures](red-native.log). New tests cover both directions, a staged edit during recovery and successful resumption after the conflict is cleared. |
| A caught assertion followed by a runtime exception could look like a combination-only failure. | Require a single terminal pytest assertion summary for the observed case as well as traceback evidence. Ambiguity yields unknown. | [Original](red-record.log) and [corrected](verified-evidence.log) runs. [MCP positive control](verified-mcp.log). |
| A conflicted comparison could record a pass for a view that omitted both conflicting edits. | Refuse conflicted candidates and test sources before recording. | The regression confirms the history stays empty. |
| Review routing ignored Python encoding declarations when checking replacements. | Detect the encoding and validate the original source bytes before offering a proposal. | [Original](red-py.log) and [corrected](verified-routing.log) runs. |
| Type preview missed wrapped CommonJS calls. A leading byte-order mark could shift first-line diagnostic columns. | Conservatively return unknown for `require` identifiers and a leading source BOM. Preserve raw source offsets. | [Original](red-ts.log) and [corrected](verified-node.log) runs. |
| Recovery after ref movement did not tell the user where the interrupted work lived. | Refuse the moved destination and include both Delta IDs and the preserved Slot path in the error. | The journal remains in place for manual inspection. |

## Checks on the candidate

- The macOS rerun covered the CLI, MCP and project crates. [Rust suite](mac-recheck.log) passed 352 tests with 2 ignored. The first run had a [Slot startup failure](first-startup-failure.txt) while testing a reserved marker. That case passed [15 consecutive attempts](marker-stress.log) and the rerun. The cause remains unresolved.
- [vepo check](check.log) passed formatting, Clippy and 26 overlapping focused tests. The [Linux run](linux-green.log) passed 45 CLI unit tests, six Slot transition tests and 11 reconciliation tests. [All 27 source checksums](linux-files.log) matched on Linux. The local VM was stopped. No new cloud resources were created.
- The Node, Python routing and evidence tests passed 10, 4 and 2 cases respectively. [Codex reported](session-mcp.log) the opt-in executable in a fresh session. A live stdio check returned status while the interaction request ran. The reviewers independently repeated their cases on the corrected build, including a genuine assertion as a positive control and staged-path overlaps during recovery in both directions.
- In the disposable trial, sharing one Cargo target between two simultaneous Slot builds let a run pick up another Slot's test binary. The final runs used separate target directories and verified file checksums. Use independent targets when comparing revisions.

The ordinary queue remains authoritative. [Six-change replay](verified-rescue.log) confirms the larger PCAB proposal still requires 18 extra attempts. A verifier whose error tail changes across replays, for example because it prints a PID, can cause rescue to abstain. This conservative behavior remains in place. [Comparison controls](verified-compare.log) include setup or teardown errors, ref movement and stale history.

## Limits

This is a local review candidate. No branch was pushed, no PR was merged, and no default installation was replaced. A virtual Slot still requires reopening on retarget. Recovery cannot automatically reconcile a new target that arrived after the process crashed. Tests cover process interruption and specific interleavings. They cannot rule out every filesystem race or power-loss scenario.

