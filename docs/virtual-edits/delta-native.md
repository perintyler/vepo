# A Delta filesystem with persistent file slices

Independent storage and integration design · 16 December 2026 · [Validation report](README.md)

**Recommendation.** Implement the filesystem as a library first. Let an agent open an immutable view, read the combined file at any byte range, splice a new piece into it, and publish a new view with one conditional pointer update. Other agents can fork that view. The MCP server and an ordinary filesystem mount can both be clients. An agent using only these APIs needs no writable mount, native checkout, watcher, ownership transfer or close-time scan. A command that requires an ordinary directory still needs a projection.

**The crucial distinction.** A piece records exactly *which bytes* to read. A semantic operation records *how edits should compose*. A write to byte 104 says nothing reliable about which declaration the agent intended to change. Keep exact bytes authoritative for reading and use Vepo's existing semantic machinery at a checked conversion boundary. This preserves the option of merging edits made by two agents in the same file.

This document proposes a design. No new mount, test or benchmark is reported here. Implementation references describe the local Slot over `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`, including local changes, distinct from the older measurements.

## 1. An example with no rebuilt working file

**Proposed behavior.** Pin a Git blob B containing `color = red\nsize = 5\n` (21 bytes). The editor replaces bytes [8,11) by the four bytes `blue`, stored as a new immutable buffer X.

```text
view 0       B[0:21]
view 1       B[0:8]       X[0:4]       B[11:21]
             "color = "   "blue"       "\nsize = 5\n"

read view 1 [6:15)     B[6:8] + X[0:4] + B[11:14]     "= blue\nsi"

fork A       B[0:8]       X[0:4]       B[11:19]   Y[0:1]   B[20:21]
fork B       keeps view 1 and can diverge independently
```

Fork A replaces the digit in **view 1 coordinates** [20,21). The digit was at byte 19 in the original. Taking an offset from one revision and applying it blindly to another is a correctness bug even if the edited span has the expected length. Bytes within X can themselves be split. A piece always points directly at an immutable buffer, so reading the latest version never needs to replay an edit chain.

**What counts as the original file?**

* For a clean repository use the blob from a **pinned commit and tree**. Make the object reachable for the life of every view. A private archival Git ref maintained through supported GC, or an owned copy in Vepo's durable object store, is required. A repository path and object name alone cannot keep an unreachable object alive.
* A local checkout can supply a cached copy by copying bytes once, verifying that exact copy against the expected blob identity, then retaining the immutable copy. A failed check discards the copy. An open descriptor, read-only mapping, matching timestamp or hard link to a mutable checkout gives no such guarantee. Avoid a verify-then-reopen race.
* For intentional unsaved-to-Git work, import a **frozen set of saved files** under the existing native capture contract, including adds, deletes, links and modes. Store the result relative to Git so an export preserves it. Quiesce writers or require a real snapshot. Independent file copies can straddle an editor save. Unsaved editor buffers require a separate editor integration.
* Pin the bytes represented by the admitted source policy. Git filters, line conversion, LFS, dirty submodules and ignored developer state can make checkout bytes differ from raw blobs. Reject unsupported transformations or explicitly import the transformed view and document its export rules. Never switch from one source to the other on a cache miss.

## 2. What Vepo already has, and the contract that would change

**Verified implementation behavior.**

| Existing boundary | Implication |
|---|---|
| [MCP range reads](../../crates/vepo-mcp/src/lib.rs#L949) cache a whole file before slicing. [Direct reads](../../crates/vepo-direct/src/lib.rs#L3228) project file operations over the Git base. | Reading an edited range can start with reconstructing the file. Keep the API and substitute a range reader where possible. |
| [MCP edit](../../crates/vepo-mcp/src/lib.rs#L1225) optionally checks the Delta ID and digest, counts matches, constructs the new text, hashes it and returns a Delta ID and operations. [Batch edit](../../crates/vepo-mcp/src/lib.rs#L1306) uses a per-file cache. | A known-range splice avoids work required by these contracts. Existing replace-all and unique-match requests still require searching the full logical text absent a sufficient index. |
| [Direct edit](../../crates/vepo-direct/src/lib.rs#L5344) lifts against the pinned Git base, preserves a rename source, constructs the next complete operation list and publishes conditionally. [Lift](../../crates/vepo-lift/src/lib.rs#L38) tries structural, anchored and blob representations. | Paying these costs per keystroke would erase much of the benefit. Preserve legacy receipts when requested. |
| [Delta identity](../../crates/vepo-core/src/types.rs#L322) includes ordered parents, base including repository root, ordered operations, conflicts and provenance. [Persistence](../../crates/vepo-core/src/store.rs#L498) serializes the full list before [optional incremental storage](../../crates/vepo-core/src/store.rs#L1089). | A tree hash cannot substitute for a Delta ID. The current writer still processes the entire operation payload even after a small edit. |
| [Native disjoint publication](../../crates/vepo-cli/src/lease.rs#L1934) can retain an earlier persisted ID while updating the operations actually visible to the owner. | Model the live root, published head and branch point explicitly. Never infer one from another. |

**Proposed interface.** A draft is a durable editable task. A revision identifies one immutable version of it. A named existing Vepo ref continues to name a canonical Delta. Expose draft targets explicitly, with no silent change to how other clients resolve Vepo refs.

```text
begin(pinnedDelta, newDraft)                            -> Revision
read(revision, path, byteRange)                         -> bytes, FileToken, type, size
read_lines(revision, path, first, last)                 -> text, FileToken, totalLines
edit(draft, expectedRevision, requestId, operations[])   -> Revision, changed FileTokens
fork(revision, newDraft, requestId)                     -> Revision
freeze(draft, expectedRevision)                         -> durable Pin
encode(pin, expectedParentDelta, codecVersion)          -> Candidate | Held
promote(candidate, expectedRefVersion, requestId)       -> DeltaReceipt | Stale
```

A revision includes a draft incarnation, monotone generation and root identity. A file token binds its revision, path, file identity and leaf version. It is an opaque precondition, **never** a whole-file digest. Check all preconditions against one input revision. Sort non-overlapping splices within each file by original byte interval and apply in reverse order. Reject coincident inserts without an explicit ordering rule, invalid ranges, overflow, type changes and ambiguous mixtures of renames with splices. A separate sequential transaction may explicitly address intermediate versions. Preserve the existing batch API's sequential behavior. A replayed request ID with identical normalized input returns the stored response. Reuse with different input fails.

Legacy clients requesting a new Delta on every edit still receive one, after encoding. For the faster path expose durable draft revisions, recovery and undo immediately. Consolidating several revisions into one exported Delta changes the granularity visible to existing history clients. That tradeoff needs explicit opt-in. Every read, search and edit in one agent session must take the same target type. Accidentally grepping the last published head after editing a draft would reintroduce wrong-tree behavior.

## 3. Storage layout and access algorithms

**Proposed design.** Use immutable, typed, length-delimited records with a versioned encoding and domain-separated hashes. A mutable draft row points into this graph. Never hash ambiguous concatenations of strings.

```text
Draft(id, incarnation, generation, root, forkPin, publishedAnchor, policy)
Root(baseCommit, rootDirectory, sourcePolicyVersion)
Directory(objectId, fallbackTreeAndOrigin?, sortedOverrides)
Override = hide | bind(objectId, childVersion)
Leaf = File(objectId, executable, pieces) | Link(objectId, targetBytes)
PieceNode = Branch(children, cumulativeBytes) | LeafList(pieces)
Piece = Slice(bufferId, start, length) | Zero(length)
Buffer = PinnedGit(repoIdentity, objectFormat, blobOid, size) | Owned(hash, size)
Pin(id, root, generation, retentionReason)
```

**Namespace.** Each directory defaults to a pinned Git tree or the empty tree. An explicit binding completely replaces the lower entry. A hidden name cannot reappear through lower lookup. Merge sorted overrides and lower entries for enumeration, checking type and normalization rules. Give a new directory created after deletion an empty fallback. A moved directory carries its own original fallback, so moving `a/` to `b/` neither consults `b/`'s old entries nor makes descendants depend on the old path still existing. Check directory cycles, parent types, destination emptiness, path collisions and both endpoints in one transaction.

A lower object's identity includes its occurrence under the original tree, independent of other paths sharing the same blob. A moved lower object retains that origin. New files receive fresh IDs, including recreation of a deleted name. Disallow hard links initially. New filesystem identities are scoped by mount incarnation and draft even when content is shared.

Use persistent ordered maps for overrides. A changed leaf copies only the ancestor map paths to the root. Every modified descendant therefore changes the relevant ancestor version. An unchanged version identifies an unchanged subtree under the same policy. Unequal versions can still describe equal bytes. A directory handle pins an enumeration version and its cursor. For live mounts maintain an in-memory parent-edge table for open objects and their ancestors. Rename redirects the moved edge. Unlink detaches the replaced object. Open descriptors continue to write that orphan instead of the replacement. An orphan has a separate lifetime pin and cannot silently re-enter the source tree. On daemon restart invalidate old handles and expose a new mount generation.

**Byte storage.** Start with a single whole-buffer slice for an unopened file. Use a persistent balanced tree with cumulative byte sizes when an edit fragments it. Keep small piece lists inline. The [VS Code piece tree](https://code.visualstudio.com/blogs/2018/03/23/text-buffer-reimplementation) motivates separating original and inserted buffers. [Xi's rope metrics](https://xi-editor.io/docs/rope_science_02.html) explain the benefit of combining summaries. Vepo needs persistence, byte fidelity and durable pointers across processes in addition to editor behavior.

```text
splice(file, lo, hi, payload):
    require 0 <= lo <= hi <= size(file)
    left, rest = split(file.pieces, lo)
    removed, right = split(rest, hi - lo)
    middle = immutable_slices(payload)
    return join_and_coalesce(left, middle, right)

range(file, lo, hi):
    seek first intersecting piece by cumulative length
    visit pieces in order until hi
    map each overlap to its buffer range, validating bounds
    return precisely the requested bytes or an explicit error
```

A write at offset starts as a replacement of the covered interval, extending with zeroes if past EOF. A truncate cuts or extends the tree. An append uses the current end inside the write transaction. Slice boundaries can land inside UTF-8 or CRLF. Text APIs validate character boundaries where promised. Binary operations preserve raw bytes. Coalesce contiguous slices of one buffer, omit zero-length pieces and rebalance after splices. Never hold nested pointers to mutable files. Track retained backing bytes as well as visible bytes. Compact fragmented spans into fresh immutable buffers when observed fragmentation or retention warrants it. A compacted version must preserve all pinned revisions, including the old representation expected by in-flight readers.

### A safe fast path for reading the original checkout

**Hypothesis.** Exploit native page caching when a checkout already contains most of the right bytes. [Linux fs-verity](https://docs.kernel.org/filesystems/fsverity.html) provides a precedent for verifying blocks against an authenticated root. The following is a portable userspace proposal, independent of fs-verity availability.

1. On an ordinary first verified decode of a blob, optionally retain a side index of block digests, lengths and line offsets. Bind it to repository identity, object format, object ID, byte length and index version. Generate it from authenticated bytes. Protect it under the same trusted, integrity-checked storage root as the source descriptors. A manifest obtained from arbitrary checkout bytes would prove nothing.
2. When a piece points into that blob, try an authorized regular checkout file under a confined root. Use safe component resolution without following symlinks and a stable opened file descriptor. Never invoke filters or fetch data from a special file. If these conditions cannot be met, skip the optimization.
3. Read every intersecting **complete block** into private memory, including the exact final block length. Validate that copy against the digest for its original offset. Serve the slice from those same bytes. A concurrent replacement can cause a miss. It cannot supply unchecked content. Never pass through the underlying descriptor or index the path a second time after hashing.
4. On any miss, decode from the immutable backing store. A missing authoritative object is an integrity failure. Keep hit rate, copied bytes, verification CPU and index storage visible. Indexing the entire repository in advance would defeat lazy startup.

This makes checkout bytes a disposable cache, including when a branch changes in the primary workspace. It may cost more than a shared decoded-blob cache. Compare the two independently. A Git pack can store an object as compressed deltas against other objects, described in [Git's pack format](https://git-scm.com/docs/gitformat-pack). A 100-byte logical read can still cause a complete cold decode.

**Line numbers and search.** Track logical byte length in every node. Add line-feed counts lazily with per-buffer offset tables or sampled checkpoints. For the [current line semantics](../../crates/vepo-direct/src/lib.rs#L2927), total lines equal the LF count plus one if nonempty and unterminated. A trailing CR and the next piece's opening LF require no mutation to either piece. Preserve both bytes. A first request for total lines can require scanning the whole file. A lossy text rendering can never be fed back as the sole source for an exact edit.

Use streaming matching across pieces for literal searches. Maintain automaton state or overlap across boundaries. For regex or parser APIs requiring contiguous content, materialize the requested file in memory. Index candidates from unchanged Git entries, remove all overridden paths including moves and deletions, then search changed logical files explicitly. A base trigram index cannot rule out a new match across a splice. Changed-region-only indexes also need boundary trigrams and correct line offsets. Delay that optimization. A piece-tree hash varies with segmentation. A BLAKE3 digest of the concatenation may still require hashing every byte on first request. Preserve both identities where they are useful.

## 4. Encoding an immutable revision as a Vepo Delta

**Proposed invariant.** For every admissible path, projecting the stored candidate over its pinned Git base yields precisely the revision's typed source leaf. The directory namespace must agree too. Unresolved conflicts or unrepresentable local state keep an explicit recovery pin. No hash of a sparse override map by itself proves compatibility with Vepo's semantic codec.

**Admission.** Begin with an existing conflict-free Delta. Pin its base commit and exact operation lists. Validate all modified paths, aliases, parent constraints, rename dependencies and unsupported modes. [Typed projection](../../crates/vepo-project/src/reconcile/source.rs#L110) already preserves files, executability, symlinks and absence. Project affected paths once into immutable buffers, or use recipes pinned to the precise projector version with mandatory evaluation before certification. Do not defer a potential conflict until after a successful command. Unchanged subtrees inherit Git identities. A first platform compatibility check may require traversing names. Retain the result only for a pinned tree and platform policy.

**Checkpoint algorithm.** Maintain a previously checked pair `(root P, Delta D)` that projects to identical source. P is the actual certified parent of this draft. A concurrent publication on a different branch cannot replace this pair.

1. Freeze revision F and pin it. Compare P and F's namespace nodes, skipping identical references. Walk only unequal child maps and their changed contexts. Include removed names by visiting both sides. The changed set is a *superset* of source differences. Extra dirty paths are safe. A lost event cannot affect this algorithm.
2. Expand to a fixed point over old and new rename endpoints, ancestor shape changes, alias siblings, replaced subtrees and policy dependencies. A directory move can be a cheap namespace edit yet require enumerating all moved files for the flat v1 codec. An ignore-policy change can affect otherwise unchanged files. Scope the first agent API to explicit source writes. Local-only files, output roots and Git-private state stay separately pinned and never auto-promote. Require a wider scan or refuse unsupported policy changes.
3. Reuse D's operation groups outside this closure. Inside it, derive each new group from the **original pinned Git leaf** and F's final typed leaf. Use [mode-aware lift](../../crates/vepo-lift/src/lib.rs#L38) for regular files, explicit link and deletion operations for whole-leaf changes, and a guarded blob fallback on a failed semantic round trip. Reverting a file to its Git base usually removes its entire group. A zero-length file is distinct from absence. Explicitly verify executable state, even for a content-only edit of a previously chmod-ed file.
4. Preserve rename intent only where a unique source exists and replay is exact. The [direct move representation](../../crates/vepo-direct/src/lib.rs#L5530) records deletion at the origin and a rename at the destination. Later edits lift against the original source. Do not infer a semantic move from every operating-system rename. A temp-file save replacing an existing name usually means content replacement. For ambiguous swaps, reused names or unsupported transformations, encode explicit terminal leaves with a reported loss of move intent, or hold if semantic equivalence is required.
5. Construct the candidate with its ordered parents, base, complete operation list, conflicts and provenance. Pin the objects and candidate before exposing the ref. Read the **stored and decoded** representation back. Compare unchanged groups against D, including operation order needed for projection. If storage normalization affects another path, expand the check. Project and compare every affected typed leaf against F. Verify dependency closure and namespace constraints again. Hold on a mismatch.
6. Record the new checked pair only if the publication preconditions still hold. A later edit may have advanced the draft during encoding. Never mark that later revision clean or replace its contents. Publish a pinned historical revision only when the caller explicitly requested that operation.

**Why skipping Git subtrees can be sound.** It relies on a checked parent, identical pinned base and projection policy, a complete persistent tree diff, identical decoded groups outside the closure and a projector whose dependencies are known. Then unchanged paths have the same operands as the parent and changed paths have been individually checked. If any premise fails, evaluate the broader set or hold. This argument applies to a mediated virtual source store. It does not authorize skipping observation of independently writable native files.

**Cost.** The current flat Delta ID and writer still consume all serialized operations. Most structural lifts consume a whole changed file. Consider a new persistent per-path operation map and versioned ID only if that cost becomes material. This would change IDs, history, import/export and client compatibility. It is unnecessary to test the piece-tree hypothesis.

## 5. Branching, composition and stale verification

**Recommended protocol.** Make each fork a durable pin on a known immutable revision. If the shared parent contains unpublished work, encode that parent **once** as a common, possibly unnamed, retained Delta before exporting the children. Both children reference that exact parent. Otherwise the same inherited edit can be misinterpreted as two independent contributions. Never throw away the shared root to save the cost of encoding it.

* **Fast-forward.** If both destination head and active draft revision match the caller's expectations, advance the task conditionally. An editor with open files keeps its own root. Adopt another root through an explicit transition after quiescence or open a fresh view.
* **Divergence.** For a common parent P, compare candidate A and destination H against P. Reject incompatible bases and unresolved shapes. Use the existing [ancestry and LCA selection](../../crates/vepo-core/src/store.rs#L1309) and [semantic composition](../../crates/vepo-core/src/algebra.rs#L259) over pinned inputs, with no output ref during preparation. Compare the merged operation groups to a checked parent and reproject only changed groups plus their closure. Validate that one-sided edits survive and that each unaffected path agrees with its parent. If independent edits overlap, preserve conflict objects or use the declared semantic policy. A byte slice offset is never a merge key in another revision.
* **A reverted inherited change matters.** Suppose P changes Git's `red` to `blue`. A reverts to `red` and H edits only size. The absence of a color operation in A means an intentional change relative to P. A simple union would incorrectly retain `blue`. Require the resulting color to be `red` and the new size to survive. If the current algebra disagrees, hold and report the discrepancy. Test this case independently.
* **Base advancement.** A Git branch moving must leave all pieces bound to the old objects. Rebase as a separate operation over the old typed base, the frozen edits and the proposed new base. Compare both sides of renames and parent shapes. Guard whole-file replacements against changed base content. A new base can alter untouched paths and eligibility. Pin a new root and run a fresh check or hold. Never reinterpret an old offset against a new blob.

**Counterexample to evidence reuse.** A verifies with `config.strict=false`. While it runs H changes only the config to true. A and H merge cleanly because their paths are disjoint. Their union has never been verified. Preserve A's result as a fact about A only. Check the new candidate again, including any newly visible paths. A successful merge cannot transfer a passing verdict.

Keep [the present fresh verification contract](../../docs/INTERFACE_SPEC.md#L370). [Strict candidate derivation](../../crates/vepo-project/src/reconcile/candidate.rs#L71) independently checks the proposed Git tree, host and Delta. [The inline receipt](../../crates/vepo-cli/src/strict.rs#L199) includes the exact prospective commit, tree, manifest, command, environment, runner, policy and log and declares itself non-reusable. A source pin alone cannot prove which bytes the adapter actually served, which external inputs the child used, or what Git commit was published. Keep the native strict path as an independent oracle until a virtual alternative has been qualified. A virtual draft check can provide feedback immediately without claiming verified Git publication.

## 6. Atomicity and recovery

**Recommendation for a first durable implementation.** Store draft records, owned byte chunks, immutable nodes, pins and request receipts in one local SQLite database. Use one write transaction for an accepted edit batch. Reserve external files for canonical Vepo CAS objects and already-pinned Git inputs. Large chunks in SQLite increase write amplification and WAL retention. Start there to test correctness with fewer cross-store failure points.

```text
edit(expected, requestId, mutation):
    build candidate from a pinned expected revision
    begin immediate
    if same requestId already completed, compare request hash and return its receipt
    check incarnation, generation, expected root and source policy
    insert missing immutable records, validating existing records
    append history and advance draft to generation + 1
    record the result for requestId and commit durably
    only then acknowledge
```

Serialize final promotion against **both** the draft version and a versioned destination ref. Every writer including drop, undo and recreation must participate in the ref-generation protocol. [Current ref CAS](../../crates/vepo-core/src/store.rs#L540) compares the previous Delta ID. An A → B → A transition can satisfy that comparison. Add an incarnation and monotone sequence where intervening movements matter. Reject mixed writers lacking this protection or explicitly promise only current-value equality. Keep canonical publication and its request receipt in the same transactional domain as the ref. If draft storage is separate, hold its snapshot pin and persist a publication intent first. Recover via the authoritative publication receipt. Never infer success from the destination ref's current value. A strict compare of *current* draft and destination requires a common transaction or a fenced draft writer across the destination update.

| Interruption | Recovery rule |
|---|---|
| Before edit commit | Previous revision remains current. No successful response was sent. |
| After commit, before response | Retry by request ID. Recover original receipt even if a later revision exists. |
| During Delta encoding or failed CAS | Keep the pin and all reachable buffers. Recompute or resolve conflicts from the same revision. |
| After publication, before draft cleanup | Read the transactional receipt. Keep any newer draft changes. |
| Missing buffer, broken checksum or unreadable Git object | Report integrity failure and retain evidence. Never return a shorter file or silently use the current checkout. |

**Verified limitation.** The existing [store](../../crates/vepo-core/src/store.rs#L256) uses WAL with synchronous NORMAL. [CAS put](../../crates/vepo-core/src/cas.rs#L93) writes and renames a temporary file without a file and parent-directory durability barrier there. Stronger power-loss guarantees require explicit storage changes. Under [SQLite WAL durability guidance](https://sqlite.org/pragma.html#pragma_synchronous), use FULL on participating write connections and validate the OS and media flush behavior. Durably install and verify external objects before recording a durable pointer. Trace all retained draft history, fork pins, encoded parents, pending publications, in-flight readers and unlinked open objects during collection. Coordinate with [existing GC](../../crates/vepo-core/src/store.rs#L1462). An ordinary process-local reader pin cannot stand in for a durable recoverable draft.

## 7. How much architecture is actually necessary?

**Recommendation.** Begin with API-only edits, then serve frozen roots through a read-only filesystem. Defer writable mounts. Ordinary writes replace bytes and may extend files. Agent splices insert and delete. A tool that rewrites a whole file supplies no edit ranges to exploit. Adding write interception also introduces mappings, kernel caching, rename semantics and synchronization. [Linux FUSE writeback](https://docs.kernel.org/filesystems/fuse/fuse-io.html) can delay callbacks. Require proof of a coherent cut on each backend before promising a live writable fork. Never expose a simultaneous writable MCP and kernel view without cache coherence and the same serialization point.

| Proposed component | Responsibility it removes on the admitted path | Remaining cost |
|---|---|---|
| Immutable versioned namespace | Full checkout and scan to discover agent edits | Persistent map updates and pin lifetime |
| Piece tree and byte reader | Rebuilding files for known-range splices and reads | Cold decoding, fragment overhead and occasional compaction |
| Draft transaction and receipt | Watcher reliance, lease cleanup and ambiguous retries for agent-only edits | Durable writes and client-visible draft history |
| Checked Delta conversion | Repeated lift on every draft mutation | Full changed-file lift, existing Delta serialization and semantic conflicts |
| Frozen mounted view | Per-candidate source copying when tools need paths | Filesystem calls, independent verification and external output policy |

**Falsification plan.** Use the companion [in-memory model](pieces.py) and [checks](check_pieces.py) as a starting oracle. Compare against direct immutable whole-buffer revisions with the same namespace, batching, pinning and durability. That simpler baseline isolates whether slices themselves earn their cost. Add random byte edits with reference arrays, stale offsets, cross-piece UTF-8 and LF boundaries, truncate, replacement, directory moves and repeated undo. Compare every encoded leaf through an independent full projection. Kill writers at each transaction boundary. Include canonical export, reload, merge, strict checks and eventual GC in any future authorized remote performance trial. If ordinary files are small and whole-file replacement wins, keep the draft model and use pieces only where demonstrated useful.
