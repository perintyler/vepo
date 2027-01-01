# Addressing a family of source repair problems by result

Run from this Slot with the same prerequisites as [SOURCE_IMAGES.md](SOURCE_IMAGES.md).

```sh
python3.13 -B research/possibility/source_product.py --compare
python3.13 -B research/possibility/source_product.py --effect-rank 0 --alias 63 --choice 1
python3.13 -B research/possibility/source_product.py --price-rank 1480312 --compare
```

The program selects a distinct Pareto frontier, reconstructs a source input that attains it, and audits one repair. The index covers a certified subfamily of the pinned source theory. It assumes static observations and three minimization objectives. They count changed paths, changed labelled occurrence bytes and physical switches. As in `source_images.py`, old and new representatives may vary subject to the observed input, caller equality and endpoint constraints.

| Coordinate | Range, zero-based | What it distinguishes |
|---|---:|---|
| `--price-rank` | 0 through 72162935 | Sets of efficient prices |
| `--effect-rank` | 0 through 1219770712063 | Sets of efficient prices paired with changed occurrence IDs |
| `--alias` | 0, or 0 through 63 when available | Local input variants with the same priced effects |
| `--passive` | 0 through 2^310−1 | Other visible choices preserved in all outputs |
| `--choice` | 0 through 2 or 4 | One efficient repair in sorted order |

Choose either price or effect rank. The default is the last price rank. Price selection returns one effect rank that realizes the requested prices. Two effect ranks can have the same price rank. The alias and passive fields default to zero. The last repair is audited by default. `--compare` recomputes the entire frontier directly on that representative. The JSON includes the input model in the form accepted by `source_images.py`, the priced XORs, the selected physical mask, source audit, and separate proof and solver counters. Each invocation builds and checks the index. For multiple lookups reuse `RepairProduct` and `PriceAtlas`. No mixed program is executed.

## Where the count comes from

There are 34 independent correction choices outside a module, three input switches in that module, six optional items there, and 310 preserved coordinates. Each has a readable occurrence, yielding 2^353 distinct input images. The three module switches return to baseline in the ordinary repair. When all three are set, two additional efficient repairs disconnect the module. These remove any active optional items, so their XOR sets identify the six item choices. For the other seven switch patterns the items make no difference to the edits. The checker enumerates just the 512 module settings, retaining 71 distinct signatures. Each of the 34 corrections adds a private ID to every answer. Hence the number of distinct priced sets of edits is 71 × 2^34.

An XOR is relative to the input. Many different histories can end at the same source image. With preserved coordinates fixed, 28 of the external toggles disappear after reversal and six have a supplier substitution. The ordinary repair keeps six optional items. Disconnection hides all six. This gives 64 × (3 × 64 + 2) = 12416 output images for that fixed setting. The number of possible prices is a different question again.

## Why the product is exact

1. Recheck the image certificate and retain its small relaxation as a lower bound with invariant observations. For each external input toggle a unit conflict proves that its designated correction or a strictly heavier change must occur. Account for paths by assigning every candidate path to a single designated path. Charges on the same file count once. Disjoint scopes pay for physical mismatches. When gate 1654 changes, three reserved switches must change by separate clauses and initial signs, keeping the physical lower bound valid.
2. Independently solve the projected module conditioned on each final setting of gate 2189. Its local charges are disjoint from the other factors. Six items are left out of the projection. On disconnection every active one must be lost. Their bytes add to a path already charged. This provides a lower price for each case.
3. Substitute each proposed repair as a function of the independent input bits. A clause holds for the entire cube exactly when its falsifying conjunction is impossible. Compare both endpoint activities likewise. The proof verifies the bills, masks, callers and all lifts simultaneously. Every omitted charged change would add positive bytes. Consequently projection cannot hide another efficient effect at the same price. Dominance filtering keeps all ties.

The index assigns dense ranks to the 71 local signatures and appends the external subset as the high-order coordinate. Inverse lookup reads the private IDs, removes them, identifies the local signature and verifies the full answer. Prices are indexed separately. Subtract the lexicographically least price from each price set. Each normalized shape needs the union of attainable translated origins. Group changes by file, enumerate its local subsets and use shifted bitsets of byte totals for each pair of file and switch counts. Prefix tables allow backward reconstruction of a realizing effect rank. The 65 shapes share two tables. This method is pseudopolynomial in the byte bound and exponential in the largest file group. Operation limits return unknown. Report represented counts separately from measured work.
