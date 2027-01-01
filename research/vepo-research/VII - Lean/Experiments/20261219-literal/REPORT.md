# Literal stopping changes the history test

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

In Envelope.Duel.Literal a path starting at a fresh vertex may stop at first visible entry, even when there is no zero diagonal there. An original input still pays its raw row. Assume a common visible predicate I and a common strict upper ID bound B for visible IDs and old targets. Rows may be arbitrary relations of attainable natural costs with visible sources. Legal extensions are finite ranked parent graphs separated from both old histories. Observations are ordered maxima, winner ID on the raw list, and winner ID on its maxima. Words retain repetitions, and only lists of length at least two have a winner.

LiteralTest.parts proves equivalence for all extensions iff three conditions hold.

1. Off compares reach between distinct visible IDs. The two-input maxima test recovers each bit. A fresh starting point uses the completed relation, so diagonal disagreements are immaterial here.
2. Pure compares winning IDs and scores, including absence, on all visible words after adding zero-cost self entries. Fresh-only words use exactly these completed paths. A fresh competitor in a threshold probe recovers the winning score.
3. Raw requires winner-ID agreement on every extension word containing an original input. This includes all-old words. No fresh candidate can then win. Apply the word tests again to the common ordered maxima.

## Counterexample and control

With sole visible ID 1, raw cost to hidden 0 is 1, and raw cost to 1 is 2 or 4. Toggle.coarse proves equality of pure winning IDs and scores before and after completion. Toggle.mixed uses one child 2 of 1. In [1,2,2] the first table selects 1 at 4 and the second selects 0 at 5. Dropping one child occurrence yields 0 at 3 in both. literal_control.py confirms these comparisons by direct traversal and checks visible lengths 2 through 29. Sol independently supplied the same table after clarifying the score requirement. A fresh Sol confirmed the scope and the remaining graph quantifier. A draft arithmetic tactic failed on unrelated existential context. The final proof isolates individual alternatives.

The Round 2 visible interface supplies the IDs, old rows, ordered inputs, lexical ties, missing paths and future parent choices. We vary the stopping convention only on abstract rows where a zero diagonal need not exist. All claims here are mathematical. A native self-path already gives the stop for free. See historytest for earlier disposable graph checks. No native implementation of the counterexample tables is asserted. [Erik Paul, Theorems 1–2](https://www.informatik.uni-leipzig.de/~epaul/MaxPlusTree_full.pdf) uses dominance in both directions for weighted automata. Here route restriction and legal realization must respect visible endpoints and fresh winners, and we compare ranked IDs including absence. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3463 from b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e to 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc. Sync and all 1001 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 857 modules, 3,761 theorems. Dependencies overlap, propext 3,551, Classical.choice 3,248, Quot.sound 3,385, 206 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-literal/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/literal_control.py
    CHECK_CHANGED_FILES="$(vepo ls 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc research/lean)" vepo check

Next remove the remaining extension quantifier.
