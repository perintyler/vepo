> This review describes the [original prototype and results](original/slices-review.md). The [current model](pieces.py) has since changed. See [the new regression results](validate_slices.txt).

# Independent validation of persistent file slices

December 16, 2026 · [Model](original/pieces.py) · [Checks](original/validate_slices.py) · [Recorded output and source hashes](original/validate_slices.txt)

**Decision.** Keep the piece-tree option alive for agent editing. The byte model agrees with independent oracles in the domains below. Its low-level publication interface alone cannot guarantee that a proposal was derived from the correct revision of the intended task. Use a task-specific transaction around the byte model before testing it with live agent work.

## Reproduced observations

Run `python3 -B validate_slices.py` inside the original folder. The script records source SHA-256 values. A failed legal-domain check raises an error. A `COUNTEREXAMPLE` line documents an ignored input validation problem even when the command completes successfully. `LIMIT` documents behavior outside the model's intended guarantees. All edits and provider faults use in-memory fixtures.

| Domain | Independent check | Observed |
|---|---|---|
| Fragmentation | Every string over `a` and LF of length 0–5, every segmentation, constructed by left-to-right concatenation. Compare every byte range with slicing and each splice with flat concatenation. | 683 segmented inputs, 13,047 ranges, 52,188 splices. All matched. |
| Search and line numbers | Nonoverlapping byte-search offsets from Python's escaped regular expressions for all nonempty needles over the same alphabet up to length four. Line ranges from a binary stream split at LF. | 20,490 searches and 9,975 line selections matched. |
| Rebalancing | Insert at front, end, middle and alternating ends. Split at every boundary of each final tree, rejoin, then delete to empty. Reconstruct bytes and subtree summaries without the model's reader. | All observed leaf bounds, sizes, LF counts, heights and AVL balance conditions held. 512 saved roots retained their original bytes. |
| Branches | Reproducible fork and mutation schedule. Compare each task after every edit, mutate insertion buffers after publication, attempt stale writes and invalid ranges. | 24 tasks and 201 historical revisions retained expected bytes, path and executable state. |
| Source drift | Simulate changed bytes, short reads, oversized reads, an I/O exception and alternating valid and invalid checkout blocks. Test block widths 1, 2, 4, 7 and 16 with a 15-byte original. | 1,950 range reads matched the oracle. Insertion-only reads made no provider calls. Missing original and checkout bytes stopped reads requiring those blocks. |

**Streaming nuance.** The search generator can return a real match in the first valid block before failing on a later unavailable block. This is correct streaming behavior. A unique replacement or replace-all must finish scanning before publishing any edit. No match count or claim of completeness is justified after a partial failure.

## Counterexamples in the initial model

The first run tested model SHA-256 `d639746143f1b3ed5dd6d6a285e83635c464b4fe2ea5caff6748555be6e617f6`. Each row starts from a separate task containing `abc`. These are malformed calls to a research prototype. No finding here establishes a failure in released Vepo.

| Arguments after expected token | Initial behavior | Required behavior |
|---|---|---|
| `0.25, 1, b"X"` | Published a revision whose next read raised TypeError. | Reject fractional offsets before splitting. Leave the original head unchanged. |
| `True, 2, b"Y"` | Produced `aYc` because a boolean doubles as a Python integer. | Reject booleans as coordinates. |
| `1, 1, 3` | Inserted three NUL bytes through Python's byte constructor. | Validate payload type before conversion or allocation. |

## Publication boundaries

**Observed model limitations.** Immediately after a fork both tasks share the very same revision token. A caller selecting a sibling by accident can use the parent's token there. The parent remains intact. Separately, starting from `abc`, a caller computes `Abc`, then another change produces `abC`. Publishing the old proposal with its original expected revision fails. Pairing that old proposal with the newly fetched head succeeds and drops `C`. The primitive explicitly supports arbitrary replacement and undo. This outcome demonstrates why a public splice operation must enforce a stronger precondition.

**Recommendation.** Share immutable file data while issuing separate task handles. Bind each read token to the repository, task incarnation, monotonic generation, root and source policy. Derive candidate edits inside the service from that precise revision. Compare against the same token at commit. On mismatch retain the proposal, then reread or merge explicitly. Never refresh only the expected token and resubmit an old candidate. Separate intentional undo or replacement from normal edit submission.

**Scope.** These checks cover a sequential, single-file Python model. They do not validate semantic Delta conversion, multi-file publication, actual concurrent transactions, disk durability, GC, malformed stored manifests, native filesystem behavior, text API encoding or performance. The tested segmentation set is finite and covers only one construction order per segmentation. Compare against immutable whole-file buffers under the same transaction and durability rules before selecting the representation.
