# Edit a file without rebuilding it

December 16, 2026 · [In-memory prototype](pieces.py) · [Checks](check_pieces.py) · [Output](piece-results.txt) · [Independent design](delta-native.md)

**Recommendation.** Start with the agent edit and read APIs. A mount is optional for this experiment. Let the first reader obtain a stable view and a range inside it. Let the agent replace the range by supplying the view token and the new bytes. The returned view is immediately readable, forkable and undoable. Use the same byte reader later for a native exporter or an experimental filesystem adapter.

## What changes

**Verified implementation behavior** in the local Slot over `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`, also the remote main tip at inspection.

| Existing operation | Work Vepo already avoids | Work still paid |
|---|---|---|
| [MCP line read](../../crates/vepo-mcp/src/lib.rs#L950) | No writable checkout. Subsequent hits use cached bytes and [line checkpoints](../../crates/vepo-direct/src/lib.rs#L5291). | On a miss, [VirtualView](../../crates/vepo-direct/src/lib.rs#L3228) obtains whole base bytes and projects the changed file. |
| [MCP replace](../../crates/vepo-mcp/src/lib.rs#L1225) | No filesystem save or watcher. | Check optional digest, search current text, rebuild the string, hash the result, [lift against the base and create the next Delta](../../crates/vepo-direct/src/lib.rs#L5344). |
| [Broad indexed search](../../crates/vepo-direct/src/lib.rs#L4877) | Some unchanged files can be read from the checkout after [Git and stat checks](../../crates/vepo-direct/src/lib.rs#L3822). | The [read path](../../crates/vepo-direct/src/lib.rs#L4247) consults a prior clean set and then reads by name. That cannot serve as a permanent immutable reference for a slice. This is a design constraint, not a reproduced grep failure. |

**Design.** A file is an ordered sequence of slices of immutable buffers. A balanced tree stores byte length and newline count for each subtree. Split twice at the edit boundaries, remove the middle, and join with a new buffer. A revision shares untouched subtrees with its parent. A slice points directly at an immutable source, including when the agent edits an earlier insertion. Reading has no history replay step. [VS Code's piece tree](https://code.visualstudio.com/blogs/2018/03/23/text-buffer-reimplementation) and [Zed's summarized trees](https://zed.dev/blog/zed-decoded-rope-sumtree) are useful precedents.

**Worked example from the checks.** Replace `41` with `100` in `let count = 41;` followed by a newline and `return count;` and another newline. Offsets are bytes, zero-based, end excluded.

```text
old file         B[0:30]
new file         B[0:12]    + X[0:3]  + B[14:30]      X = "100"
read new[10:16]  B[10:12]   + X[0:3]  + B[14:15]
                 "= "         "100"     ";"            → "= 100;"
```

**What if the original checkout changes?** Bind the initial source to a pinned Git blob or an explicitly imported immutable buffer. Use the checkout for a range only when the returned bytes can be verified. [The optional indexed source](pieces.py#L41) builds a trusted per-block digest table once, copies just the intersecting blocks from an untrusted provider, verifies the copied blocks, and returns the requested portions of those very copies. Mismatch or missing data triggers verified fallback. If both fail, fail the read. A real implementation must bind the manifest to the original object ID, length, block layout and hash algorithm, keep the source recoverable through Git GC and restrict reads to safe regular files. On a cold start [packed Git objects](https://git-scm.com/docs/gitformat-pack) may require decompression and delta reconstruction. Prefer using an already pinned decoded buffer for ordinary small files.

## What the experiment established

**Reproduced observation in the model only.** Run `python3 -B check_pieces.py` from this directory. Seven checks passed. No wall-clock measurement, live mount or repository fixture is involved.

* A retained old version survived edits, rename, a concurrent sibling and restoring the previous bytes. All six orders for three proposals from a single revision accepted only the first. The model serializes these operations and cannot prove a real database transaction.
* 500 deterministic random splices matched a flat byte-string oracle. All retained versions were reread. Additional cases covered empty files, trailing newlines, split CRLF, UTF-8 byte splits, binary data and a search crossing pieces.
* With 4-byte demonstration blocks and a simulated mutable checkout, an edit and a read entirely within the insertion generated zero provider calls after initial indexing. A crossing read requested original blocks [0,4) and [8,12), skipping the replaced block. A changed checkout block fell back to its original. A missing checkout and corrupt fallback produced an explicit error.

**Limits.** The trusted import and newline index touch the complete initial buffer. The prototype holds it in memory for its fallback. The checked reader can fetch extra bytes at block boundaries. A full read still allocates its full result. Repeated tiny edits can retain large buffers and fragment the tree. There is no durable store, real Git I/O, filesystem, text encoding policy, multi-file transaction, semantic lift or power-failure test here. The model uses identity tokens local to one process. It is a correctness sketch with no speed claim.

## The smallest useful interface

**Proposal.** Expose two opt-in operations without changing existing responses.

```text
read_span(view, path, lines) → bytes, start_byte, end_byte, view_token
splice_batch(task, expected_view_token, edits[]) → new_view_token
```

Have the tool return opaque coordinates that the agent can echo. Use byte offsets internally. Support selecting an exact substring within the returned range so the agent need not count UTF-8 bytes. Validate the task, generation, file type and all coordinates against the one expected view. Reject ambiguous overlapping edits or same-position inserts unless ordered explicitly. Apply disjoint splices in descending original offset order within each file and publish one new root atomically. Keep the previous root on failure. A changed head requires a reread or explicit merge. A stale verification result belongs to its old root.

**Where full work remains.** Global replace must find all matches or establish uniqueness. A match may cross multiple pieces. Use a streaming matcher for supported cases. Edited paths must bypass base-only negative search filters. Existing whole-file digests, semantic operations, and [Delta IDs](../../crates/vepo-core/src/types.rs#L334) have distinct meanings. A view token cannot stand in for any of them. At the first operation needing a canonical Delta, lift touched files against the pinned base and check that projecting the resulting operations reproduces the exact typed leaves, rename endpoints and absences. If a lossless representation cannot be produced, retain the version and report the conflict. A merge producing different bytes requires new verification.

**Deployment decision.** First shadow the read and edit APIs on existing fixtures and compare every returned range, match and exported typed leaf. Before making draft views user-visible, store immutable buffers and a recoverable revision root with transactional task updates and GC pins. Keep speculative branches private until selected. Evaluate short-lived drafts against the current cached path, a plain immutable whole-buffer-per-edit approach, and the piece tree. Compare many local changes, one-shot rewrites, large generated files, cold indexing, retained history and final publication. If whole buffers win on normal files, use them there. A filesystem mount becomes worthwhile only for consumers that require paths.
