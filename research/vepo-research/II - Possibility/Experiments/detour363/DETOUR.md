# Two-file routes between lexical source projections

Run from the repository root with the two Git projections in VISIT_PROOF.md available.

    python3.13 -B research/possibility/detour.py
    python3.13 -B research/possibility/detour.py --ranks 0 1000000000000 --moves

The default checks both historical endpoints, a seven-file obstruction, two indexed maps and an identity. The second form emits ordered lists of simultaneous switch IDs. Start with the indexed model, also setting bit 2183 to bit 1399. Toggle every listed ID in a batch before reading any affected stream. Detour.image returns its bytes and the empty string means absence. No selected source is written or run. Each trace digest covers a newline per batch and then each changed zero-based file index in increasing order (four bytes big endian) followed by the binary SHA-256 digest of its resulting bytes.

## Family

Use the item streams and observation rules of SOURCE_ORDINAL.md. Split addition 1399, an implementation of BaseMerkleCache, at LF boundary 13. Opening, initial methods and final brace retain the old switch. The intervening methods use 2183, which requires 1399. Rebuild every obligation. Setting the two bits equal recovers every byte and clause of the old family. For injectivity, even letting the last brace vary independently passes the per-file tests. This gives a lower bound from the old 534-digit population. There is no count here for the extra maps.

## Why the bound holds

On any pair of valid staged maps, allow revisiting a file. Width counts distinct files changed in one step. First identify mutually implied variables with quotient. Each representative carries the union of their file labels. All components fit two files and some cover two, so the donor pair requires at least two even on routes with reversals.

The eleven groups in PLAN are checked sequential [autarkies](https://arxiv.org/abs/1505.02371). The first group touching a reduced clause has a true literal in it. Overwriting one group at a time therefore preserves every model. The untouched clauses depend only on the other variables. Starting on either side, perform these overwrites, skipping already correct bits. The resulting endpoints agree on all fourteen original switches in the plan.

Use DIRECT_ROUTE.md on the untouched clauses with width two. Two proposed groups seed discovery. Both must fit the bound, and every original residual variable begins active. A hint is just another proposed move whose failure is assumed in the contradiction argument. The resulting library includes the hints, the generated moves and every singleton. The proof checks that for any pair differing on more than two labels one can advance at least one endpoint by copying a nonempty part of the difference using this library. Otherwise switch the remaining differences at once. Concatenate the left overwrites, this direct route, and the reversed right overwrites. Every difference changes once. Only agreeing switches inside PLAN can change temporarily, each at most twice. This bounds the cost of a detour uniformly.

The seven-file example has exactly two valid assignments among all 2048 ways to choose differing coordinates with agreements fixed. Every route keeping agreements fixed needs a seven-file step there. This is a lower witness for direct [reconfiguration](https://arxiv.org/abs/1404.3801). Allowing temporary edits changes the optimum.

## Costs and limits

The implementation tries a direct order first. It chooses one old and one new witness per projected clause, rejecting choices that would tie too many files. It then packs the order as in DIRECT_ROUTE.md. If that fails, use the proved construction and try to omit temporary changes. Replay checks every step on the original staged clauses, verifies the actual affected bytes, and counts toggles. The 49 groups include two hints. The proof charges 1135489 literal visits, excluding discovery of the family, quotient, ancillary mask operations, packing and replay. Counts describe work on these inputs only.

The donor route takes 92 batches and 184 writes. The original eight-file optimum used 21 batches and 167 writes. Smaller peak transactions can cost more overall. On the seven-file example this heuristic uses five temporary switches, while a separate bounded search finds two. There is no claim of minimal length or temporary support. Constraints are lexical, including possible spelling collisions across packages. No compilation, behavior, atomic filesystem update or speedup guarantee follows.
