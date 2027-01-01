# How many costs must change together?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Take any fixed finite rectangle of optional natural shortest costs. Edits.Same is Round 2 substitution with the interface in Data.row. Duel.history identifies it with equal visible reach and equal simultaneous outcomes on every word of at least two visible inputs, including absent answers, repeated labels, summed distances and lexical ties. Atomic.Road allows arbitrary intermediate tables and concatenation. An edge must preserve substitution, change at most k distinct cells inside the rectangle and touch only permitted columns. Zero-change steps and off-rectangle differences are harmless. Linked allows every column.

* Atomic.decompose holds for each k, even zero. A path from T to U exists iff for every target j one can copy U's j column into T along some k-path altering only j, with other columns fixed in the box. This compares existence, without a bound on the number of batches. In particular the minimum width for equivalent endpoints is the maximum of the separate minima, taking zero for no targets.
* Atomic.upper proves sufficiency of d, the number of distinct listed inputs, for all equivalent endpoints. Atomic.count identifies this with the list length for distinct labels.
* Atomic.family supplies sharp instances at every d≥2 with inputs 3 through d+2 and only three targets 0,1,2, all hidden. Costs lie in 1 through 5 at both endpoints. Every path requires width at least d even with arbitrary edits elsewhere and no bound on intermediate costs.

Cells.columnTest separates all winning and losing obligations by column against a common reference, including missing outcomes. Visible reach separates too. Therefore choosing columns from equivalent tables preserves substitution. Project each step onto one column within a fixed background. The differing cells are a subset of the original ones. Conversely transplant each individual route into the current background, and concatenate. A direct replacement per column always suffices at width d.

For the lower bound group occurrences into input 3 and the rest. In that order the three target cost profiles are (3,3), (1,5) and (5,1). Change only the first to (2,4). On unbalanced counts a rival is strictly cheaper in both tables. On balanced counts all tie, and zero wins. In every intermediate table the word [3,x] for each other x must still have target zero with total six. All those cells stay present. Any step changing the cost at input 3 must therefore change all d entries of column zero. This is a fixed-table obstruction. It does not assert that either endpoint is a reflexive DAG or that a native operation edits costs directly.

## Checks and comparison

[Mouawad et al. on shortest paths between satisfying assignments](https://arxiv.org/pdf/1404.3801) use a solution graph and Hamming adjacency. Here the question is the least allowed number of simultaneous changes in an infinite alphabet of distances. The product argument is elementary. The relevant additional content is the separation of all history obligations and the tight three-column witness. A fresh Sol critic independently obtained the factorization and a reflected family, using longer full-support words to pin the moving column. A second Sol verified the statement includes arbitrary detours and counts only distinct in-box changes. Costs unknown.

atomic_control.py checks both profiles, doubled input label lists and widths at d=2 through 8. Direct pair answers allow just the 14 endpoints and rule out 494 proper subsets of the prescribed changes. The full history test at d=2 accepts both endpoints as equivalent and rejects the anchor-only change. Native translation takes the stored parents and label order of a disposable Vepo chain. Individual projections preserve equivalence on deleting a dominated base. A live cost increase fails precisely at its changed column. The edits are synthetic on those extracted tables.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3286 from b52a0431dbe928bf31dd6672f482f7d69879fbc998a0d6ee114e6f6ef6c5c6a4 to 26642355b7912b7517bd32520b4c71e966644fd20944285a61ed604c6298a798. Sync and all 511 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 426 modules, 2,207 theorems. Dependencies overlap, propext 2,077, Classical.choice 1,883, Quot.sound 1,966, 128 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-atomic/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/atomic_control.py
    CHECK_CHANGED_FILES="$(vepo ls 26642355b7912b7517bd32520b4c71e966644fd20944285a61ed604c6298a798 research/lean)" vepo check

Next confine paths in this infinite graph to a finite cost range.
