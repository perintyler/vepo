# How many packed answer words buy a limit on query work?

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, same saved c8 bases and offline hypothetical shared updates as cohort76. A word has 32 bits in fixed origin order. Bit j is one exactly for the line two column one issue at branch j. Its other possible answer is line two column nine. Only that diagnostic payload is compressed.

## Structure

Verified that assignment j equals assignment zero toggled on the five-bit index j embedded in physical positions [3,9,0,1,6]. A shared toggle on those positions therefore permutes result indices by XOR. Other toggles contribute one common weighted count z in 0 through 10. Verify the compiled threshold of five, which saturates the outside contribution at five. For each of the six cuts store a canonical word of comparisons. Each set index bit of the toggle swaps the two halves of every corresponding block, an application of [butterfly permutation networks](https://www.princeton.edu/~rblee/ELE572Papers/EfficientPermutations_LeeShiYang.pdf). A stage uses two shifts, three XORs and one mask AND in the written implementation. The packed word itself is never XORed with the branch index to permute it.

## Restricted optimum

Consider storing literal answer words and choosing one per request followed by at most r such coordinate swaps. Count payload words, allowing the selector to be free for the lower bound. The five nonsaturated words generated disjoint orbits of size 32. The saturated word is fixed. In a free orbit every stored seed covers precisely a Hamming ball of radius r in the five-dimensional cube of translations. A minimum covering code per orbit plus the constant word is necessary and sufficient. This is the ordinary [binary covering code problem](https://leapsinbounds.org/constants/covering-code-2-5-1/) applied to answer words. Sol's more general statement uses cosets of the individual row stabilizers. The orbit argument and coverage lower bound are Lean candidates.

| Stage limit | Seeds per free orbit | Total literal words | Payload bits | Example routing bits | Actual swaps over 4096 inputs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 32 | 161 | 5152 | 0 | 0 |
| 1 | 7 | 36 | 1152 | 131 | 1300 |
| 2 | 2 | 11 | 352 | 42 | 2600 |
| 3 | 2 | 11 | 352 | 42 | 2912 |
| 4 | 2 | 11 | 352 | 42 | 3328 |
| 5 | 1 | 6 | 192 | 0 | 4160 |

Exact small covering search fixes the first center at zero by translation. Branch on each possible center covering the least uncovered point. Prune only when remaining ball volumes cannot suffice. 815 search nodes across six radii. At radius two the two opposite corners suffice. Larger budgets may use any smaller-budget solution. Swap counts are for the returned covers and nearest center, with first-center tie resolution. No secondary optimization. Routing bits encode five-bit centers and a 32-entry fixed-width center selector, with implicit indexing at zero and five. Also charge five low-half masks of 32 bits for a general swap network, fixed position extraction, count logic and address selection. These are logical packed sizes. The Python experiment uses containers, and can synthesize the constant word instead of loading it. An arithmetic circuit can avoid payload storage entirely.

## Controls

A dense direct table needs 4096 words, a scalar truth table 4096 bits with 32 indexed loads and packing, a two-index table 11 × 32 words, and threshold saturation plus direct orbit selection needs only 161 distinct words. Dense lookup skips extraction. The shared decomposed versions gather five index bits and compute the common score by two masked population counts, weighting and clipping. The strongest specialized bit-sliced alternative uses five plane XORs, twenty Boolean adder operations and four threshold operations, plus the same outside score and broadcast. It needs no stored answer words. The general twelve-plane circuit uses twelve, 41 and four operations respectively. All answers agreed exhaustively. The setup comparison ran 135168 individual observer evaluations and 1890 swap stages across the tables and audits. The trial included 49152 word query credits and 131072 independent scalar evaluations on a broken subcube. A single extra flip on branch 23 invalidated the index rule for 300 shared states. The general bit-sliced version remained correct.

The method presumes a verified subcube and shared future masks. Returning 32 actual reports still costs 32 output positions, individual provenance and any required availability observations. There is no universal speed claim or storage lower bound for unrestricted computation. Next seek a certified repair for sparse departures from the regular origins.

## Replay

Python 3.13.12. Run python3.13 -B test.py with the frozen forks75 sibling files and compare to first.txt. Two identical passes. No new binary or native run.
Evidence manifest SHA-256 3a0a0e09306203fcab6b0985cead1cad98e361e0720027e2cde8e8e78668b09d.
