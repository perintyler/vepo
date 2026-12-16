# Can agents edit a virtual draft safely?

16 December 2026 · [Design](delta-native.md) · [Prototype](virtual-edits.md) · [Slice review](slices-review.md) · [Store review](store-review.md) · [Skeptical review](skeptic-review.md)

**Decision.** Proceed with a small experiment in checked edits against a pinned revision. Begin with immutable whole files as the control. Keep the piece tree experimental. **Block production publication through the existing batch path for renamed executables.** The isolated round trip reproduced a silent change to the Git mode. This investigation changed only the research prototype.

## What passed and what failed

| Evidence | Observation | Limit |
|---|---|---|
| [Independent byte oracles](validate_slices.txt) | 683 segmented examples, 13,047 reads, 52,188 splices, 20,490 searches and 9,975 line selections matched. Retained roots, fork histories and 1,950 indexed ranges passed. | Finite examples on an in-memory byte model. Initial indexing still reads the original. |
| [Original observations](original/validate_slices.txt) and [revised checks](validate_slices.py) | Fractional and boolean offsets, integer payloads, sibling tokens and substitution of a new token into an old proposal exposed five gaps. The revised model rejects those cases and nonbyte search terms. | An in-process object token is a model. A service must issue and check opaque task-specific tokens and construct proposals internally. Explicit restore remains a separate operation. |
| [Transaction oracle](validate_store.txt) | 120 serialized event schedules, 4 stale requests after undo or recreation, a writer exclusion check and 10 abrupt process exits passed. | Independent SQLite specification with all objects in one database. No integrated durability, filesystem power-loss or external garbage collection guarantee. |
| [Real MCP and Git export](roundtrip.txt) | Six workflows each edited four files. Reopened reads, line ranges, stale digest rejection, symbol reads and positive and negative grep agreed. A shared-parent revert and an independent edit both survived composition. **Two workflows failed mode comparison.** | Fresh MCP processes. Draft bytes cross the existing API at publication. There is no integrated draft store or real mount in this test. |

### Reproduced publication failure

The fixture starts with an executable script committed as mode `100755`. Move it to a previously absent path with `vepo mv`, edit the destination, reopen, export into a private branch of the fixture, and compare the Git tree. The single-edit path preserved the mode. Batch edit returned the intended text while exporting `100644`. This happened both with a replacement and with full bytes produced by the piece tree. Neither the digest nor the text alone catches it.

**Verified implementation behavior.** [Single edit](../../crates/vepo-direct/src/lib.rs#L5356) preserves an existing rename and derives the source mode. [MCP batch](../../crates/vepo-mcp/src/lib.rs#L1384) instead looks up the destination in the base, defaults its absent mode and drops its old operation group. The tested branch contains the same batch logic as its base. Independent verification of the base binary was outside this run.

**Required fix.** Make both paths use the current typed virtual entry, preserve rename provenance and any pending mode change, and check all affected paths after lifting. Include both rename endpoints, executable bits, symlink targets, absence and directory shape. A failed conversion must retain the draft and leave the public ref untouched. Use the regression below as a gate. Repeating single edits does not provide multi-file atomicity.

### What virtualizing edits would buy

The piece tree can insert bytes without rebuilding the rest of an indexed file. A reader can access only the pieces it needs. The optional checkout reader verifies copied blocks against trusted digests and falls back to pinned data. A late provider failure can occur **after** a streaming search has yielded a match. Complete any scan needed to establish uniqueness or completeness before mutating the draft. Keep suspect partial output out of verified results.

A separate benefit comes from postponing canonical Delta encoding. A third comes from never opening a directory for discarded candidates. Those savings can exist with flat buffers too. The prior native pilot used ordinary file writes and measured no MCP editing. No speedup follows from that pilot or these correctness checks.

### Reproduction

The tested product tree was `528a3c7f2630f9c05634c6dd579a5a01cf2c38ff` in commit `868236b96d6911e454aea3f48e89bc838dc5b3cc` over `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`. The binary digest and fixture revision are in [the raw record](roundtrip.txt). Build with `cargo build --locked --offline -p vepo-cli --bin vepo` from the repository root with dependencies available. From the folder containing these scripts, run the following with Python 3.11 or newer and Git.

```sh
python3 -B check_pieces.py
python3 -B validate_slices.py
python3 -B validate_store.py
python3 -B validate_roundtrip.py ../../target/debug/vepo
```

The last command intentionally returns status 1 on the tested build because the modes differ. A correct fix should produce an empty discrepancy list and status 0. The fixture uses a temporary Git repository and a temporary home directory. It never pushes. The SQLite harness terminates its own disposable child processes. [The original input probes](original/validate_slices.py) reproduce pre-fix behavior.

### Remaining decision gates

1. Establish the typed publication gate and a shared edit contract before a writable rollout. Preserve sequential semantics of the existing batch API. Give checked splices explicit same-revision coordinates.
2. Compare ordinary agent operations with checked ranges on flat files, then defer encoding, then add pieces, then enable checked checkout blocks. Hold output, durability and cache state equivalent at each step. Stop at the simplest variant delivering a workload win.
3. Test the integrated store with concurrent existing clients, base movement, disk full, missing objects, interrupted publication, retention limits, staged content and recovery. A frozen root must remain reachable until durable promotion or explicit discard.
4. Measure full workflows on authorized remote hosts, including time to a trusted answer, memory, retained bytes and cleanup. Include native Git controls. No benchmarks or new infrastructure were used here.

The published original fixture omits an extra trailing blank line in two Python files. Its [output](original/validate_slices.txt) was regenerated against that copy. The original report retains the initial local hash. All behavioral results matched.
