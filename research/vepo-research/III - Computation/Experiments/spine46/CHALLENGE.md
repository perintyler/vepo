# Independent challenge to first-rejection ordering

Paper audit of the zones33 source copies and the tiling45 transfer argument. Inference cost unknown. No native executions.

## Rejection by a prefix of visits is unstable

Take three adjacent byte offsets whose anchor bytes are space, LF, LF. Menu A swaps the first two bytes and leaves the third alone. Assume all three offsets initially carry their source LF-membership masks, as in record_mode.

- With the first two offsets Plain and the third still Unknown, finishing the current visit map freezes the second offset. A rejects.
- Once the third offset has an eligible plain visit, it supplies the last LF. Both menu offsets are now mobile and their LF deltas sum to zero. A admits.
- If a later call observes the third offset as a lex start or has any nonplain visit there, that slot becomes permanently Blocked. Finishing again freezes the second offset and A rejects.

These are legal updates of the source state machine. A lexical call ending does not finalize the accumulated zone map. Overlapping calls can destroy a reset that a prior call supplied, and an Unknown offset can supply a reset later. Using the first failed application of fits to a partially collected visit map is therefore unsound as a source-level scheduling rule. This is a visit-map witness, with native reachability of the specific history left open. Deferring until global finish avoids this witness but leaves an ordering proof to supply.

Unknown also has independent consequences. An unvisited offset can still reject a change of LF membership via the initial mask, and a visited site still uses that initial restriction unless the final zone permits a space/LF exchange. A scheduler cannot treat initial LF rejection as irrevocable in point mode or treat finished Unknown offsets as unconstrained. Offsets that only differ in ordinary non-LF bytes have no rejection from the initial mask on the supported domain.

## Prefix causality remains an additional premise

The blocker from a later start is inserted only after Builder::message decodes the logged row and column under the anchor's own line map. In the example the byte point of the second offset is row zero, column one in the anchor and row one, column zero after the swap, taking the first offset as column zero. Comparing the encoded points cannot establish whether the starts refer to the same byte. Same-byte starts, or a weaker invariant sufficient to preserve the next rejection, must be justified before using the later blocker to order a split. A proof that assumes all eventual free choices preserve all starts is retrospective and only compares members of the same finished product. The ordering theorem needs a prefix argument for products on both sides of the proposed split.

One sufficient route would couple byte offsets, effective scan actions and parser decisions under the surviving prefix conditions even when intermediate points differ. It would explicitly cover overlapping visits, starts and retries, and any forced recovery advance. Then provisional observations would have to yield an irreversible rejection at a menu fixed in every still reachable product. Add final strict LF membership at Unknown sites, final mobile fragment boundaries and their per-menu LF sums as separate obligations. Reversing final LF checks by byte order can account for an already fixed run. It supplies no ordering between the strict or recovery decision that creates a run boundary and another menu evaluated inside it.

## Exact combinatorial test

In any residual box containing whole products, form the anchor's ordered list of rejected free coordinates. For each other product D in the box, its earliest coordinate fixed opposite to the anchor must precede every coordinate on that list that is free in D. Indeed, D follows the anchor spine until its first opposite fixed value. A free coordinate tested before that point cuts D into both children and forces repeated observations under this traversal. If the condition holds for each D, every split sends each reachable product wholly to one child, and recursive narrowing observes each product once. Equivalently the next queried coordinate must be fixed in every product still present at that split.

For the two-menu tiling with products 00, 10 and *1, a visit to 00 must check the second coordinate before the first. An ordering based only on which exclusions occur in the singleton's final receipt cannot distinguish this from the reflected tiling 00, 01 and 1*, which needs the reverse order. These are abstract tilings. Native geometry could provide distinguishing evidence. The finished Anchor retains masks and zones but discards visit history. A genuine chronological scheduler would need to retain suitable provenance during recording or derive equivalent information with a work bound.

Exact-only fallbacks also have to satisfy the same split invariant. A rejected certificate accounts for the anchor's exact text fiber, but by itself establishes no order among its differing menus relative to other products. One sufficient condition would be a coupled transcript up to the abort that provides each of the required separating tests. Otherwise the existence of valid products elsewhere in the residual box cannot be ignored. Fresh work counters start empty in the current traversal, so equality of fully coupled step histories addresses transfer of the step limit within a product. It does not establish prefix causality when two products have different histories.

The source state machine refutes early finalization of visit prefixes. The audit leaves open whether native Go constrains all actual overlaps and fallback cases enough to admit an ordering that meets the split invariant.
