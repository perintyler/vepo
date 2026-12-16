# What must survive an agent edit?

December 16, 2026 · [Model](validate_store.py) · [Captured output](validate_store.txt) · [Storage proposal](delta-native.md)

**Recommendation.** Proceed with a draft-only experiment using one transactional store. Treat the task pointer, immutable draft bytes, retained roots and retry receipts as one durability boundary. Require the same boundary for publication into a canonical ref or keep an explicit recoverable handoff. These requirements apply equally to whole buffers and slices.

## What was actually tested

**Reproduced observation in an independent model.** Run `python3 -B validate_store.py` in this folder with Python 3.11 or later and SQLite WAL support. No Vepo executable, real task, checkout, mount or benchmark is involved. Serialized cases use in-memory SQLite. The worker-exit and two-connection cases use fresh disposable databases in the system temporary directory with WAL and synchronous FULL. Each database is deleted when its case ends.

| Check | Outcome |
|---|---|
| [Serialized races](validate_store.py#L166) | All 120 permutations of two edits, an independent destination writer, promotion and collection agreed after every event with an oracle using plain bytes. Both agents start from one draft. Promotion must observe the original draft and ref together. |
| [Undo and recreation](validate_store.py#L198) | Four cases ended with the original value after undo or deletion and recreation, independently on each head. Checking only that value would accept the stale request in all four. The generation or incarnation rejected it. |
| [Retention and integrity](validate_store.py#L215) | Collection retained a frozen source after head movement and removed it after the last pin was released. Corrupting an active source stopped both promotion and collection, leaving the destination and an unrelated orphan intact. |
| [Mutual exclusion](validate_store.py#L238) | A second connection attempting a write or collection while the first held an immediate transaction returned SQLITE_BUSY. Collection succeeded once the first rolled back. |
| [Abrupt process exits](validate_store.py#L130) | Two operations times five boundaries. The worker exited without unwinding after validation, byte insertion, head movement, receipt insertion or transaction commit. Freshly opened databases exposed the old state in the eight precommit cases and the new state in the two postcommit cases. Integrity and foreign-key checks passed. Each case replayed once, moved the head again, collected and replayed the old request. The original receipt and bytes survived without rewinding the newer head. Reusing the request ID with a different mutation failed. |

The model has one draft and one destination. A buffer represents an entire version. The mock encoder prepends a fixed tag. Each head token includes an incarnation, sequence and content key. All pins are preinstalled while the source is still reachable. [The transaction](validate_store.py#L64) checks the request fingerprint before checking the current heads. It returns an existing matching receipt even if the task has moved. Otherwise it validates preconditions inside the write transaction, writes immutable bytes, advances one pointer, records the receipt and commits before success.

**Important boundary.** The model accepts promotion as publication of a frozen candidate to a separate ref. A subsequent edit can advance the draft independently. Publishing the candidate never mutates, discards or declares a newer draft clean. Integrating a winning candidate back into an active editor needs a separately guarded transition. A verification result cannot be transferred to a newly merged root.

## Production compatibility

**Verified implementation behavior.** Source inspected in the local working revision over `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`.

* [Delta identity](../../crates/vepo-core/src/types.rs#L334) includes ordered parents, base, operations, conflicts and provenance. Equal file bytes can represent different Deltas. A draft version is a separate token.
* [Persistence](../../crates/vepo-core/src/store.rs#L488) holds a publication lock and commits Delta, parent, ref and log changes together. [Ref comparison](../../crates/vepo-core/src/store.rs#L540) tests the old Delta ID. This enforces current-value equality. A draft protocol promising to detect intervening operations needs an additional sequence and nonreused incarnation on every mutation path, including undo, recreation and compatibility writers.
* [GC](../../crates/vepo-core/src/store.rs#L1455) takes an exclusive lock across its sweep and traces retained Delta roots, parents and incremental bases. [The explicit pin API](../../crates/vepo-core/src/store.rs#L1983) stores a Delta ID. An unpublished slice tree has no automatic reachability there. [Root discovery](../../crates/vepo-core/src/store.rs#L1560) conditionally reads the pin table and skips failed rows. Mandatory draft roots need fail-closed enumeration. Treat a failed read as a reason to postpone deletion.
* [Connection settings](../../crates/vepo-core/src/store.rs#L254) use synchronous NORMAL. [Blob installation](../../crates/vepo-core/src/cas.rs#L93) writes and renames a separate temporary file. The model eliminates this cross-store boundary. A passed process-exit check cannot establish media durability or validate that path.

## Decisions before integration

**Inference and recommendations.**

1. Scope request IDs to the caller, repository and task incarnation. Fingerprint the intended operation, target, expected tokens, policy and input bytes. A retry of an old result must be clearly identified as such. Never return an old result as the present head.
2. Define a retry and history retention policy. This model retains every successful receipt and its result forever. Indefinite retries would defeat bounded storage. Expiration needs a way to distinguish expired requests from new commands, such as client epochs with a persisted cutoff. A client promising readable historical versions also needs independent pins beyond the retry window.
3. Acquire the reader or conversion pin atomically with observing the selected root. Keep canonical parents, Git inputs, chunks, pending publication state and reader pins reachable through collection. Release pins by unique ownership token only after another reachable pointer or an explicit discard is durable. Test faults during pin creation, expiration and sweep in the integrated implementation.
4. If publication requires both current draft and current destination, validate both atomically. A pinned old source still exists after another writer edits it. Its existence says nothing about which draft is current. For separate stores use durable publication intent and a fenced writer protocol with destination-side deduplication, or narrow the operation to publishing an explicitly named immutable snapshot.
5. Test a real codec round trip and the full GC graph separately. Require real application restart, missing external object, interrupted storage installation, full disk, transaction failure, migration and concurrent legacy writer cases before enabling durable edits. The experiment only covers process exits at statement boundaries, a finite set of orderings and one lock contention case. It does not exercise physical power loss, scheduler fairness, large WAL behavior, mounted writes, actual Delta encoding or semantic merges.
