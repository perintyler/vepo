# Exact delay sensitivity and minimum fixed raw probes

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## What changes

Mark a cell (source x, target j) when x occurs in some pure visible word of length at least two won by j, with repetitions allowed. Cells.usedActive connects this definition to the earlier Cells.Active. Round 2 Algebra's restriction argument retained the distances of live candidate columns. Cells.lean and Victory.lean previously established active support and an abstract covering word. This step gives the exact condition under simultaneous delays, an executable mask including reach, an executable probe suite, and its optimality under a specified test model.

A delay means every attainable new cost on a visible source has an old cost at most that large for the same cell. Deletion is allowed. Cells.exact proves equality of the pure envelope iff every marked cell still attains the old shortest cost. The aggregate inequality on a winning word is a sum of nonnegative changes. Equality forces each change to vanish. Conversely the original winning cost remains available and no competitor improves. Cells.history adds equality of visible reach and common Bound for Round 2 substitution with ordered maxima and raw and reduced winners over legal separated extensions. No unit, triangle or acyclicity assumption.

When an edit is purely a cell mask, Cells.mask and least give the least mask by inclusion. Retain marked cells and all reachable visible-to-visible cells. The mask keeps all original costs within a retained cell. An unmarked visible cell can tolerate a larger finite shortest cost yet still require retention for reach. This is an abstract table projection. It authorizes no deletion from a repository.

## Fixed tests

CellCover recovers exactly the marked sources of j from Guarded.greatest, given a Correct query and a Valid table with a Listed presentation. CellSuite.sample runs the verified word search with those inputs required. There is a return for every live target. Any returned word is won by that target and includes every marked source for it. The word may be long. The number of suite entries alone does not measure total length or work.

CellTests.calibrated uses the earlier threshold construction to build a legal probe with at most two parents per fresh vertex, using only fresh inputs in its final request. It depends on the original table, interface and bound. CellTests.tests proves that for any bounded delay, equality of visible reach and the expected raw label on every probe is equivalent to full substitution. No displayed cost is required from the test subject.

CellRaise adds one to all attainable costs in a single column. It preserves reach. For a live target, equivalence breaks, but every raw check won by another label keeps its expected label even through an extension. CellMinimum.ready and minimum give an optimal fixed list for duplicate-free target lists. Every complete calibrated list of individual positive raw-label checks must include every live label. This quantifies over arbitrary bounded relational delays preserving visible reach. The proof need not assume rival checks legal, which strengthens this lower bound. It does not cover multi-output, adaptive, score-reading or restricted realizable-DAG cost models. No lower bound on compressed representations follows.

Compare [Krauthgamer, Nguyen and Zondiner on terminal distance preservation](https://www.khoury.northeastern.edu/home/hlnguyen/papers/dpminor.pdf). Here the selected hidden IDs, rank ties and score observations through extensions determine the exact simultaneous sensitivity. No graph minor construction or priority claim.

## Controls and reviews

Sol independently derived the condition and the balanced-tie limitation under nonmonotone edits. A second Sol audited the seven files and rechecked the integration change. Costs unknown. The general-edit mixture question is tracked separately.

cell_control.py rebuilds every fresh probe graph independently and evaluates the resulting raw winner. On a 3×3 table, the first-ranked target is live exactly on balanced mixtures of the first two sources with no third source. Its third cost is unmarked. Learned probe lengths 4, 6 and 81 illustrate why minimum test count and minimum length differ. A second table separates reach-only cells. The disposable native chain supplies stored parent relations and lexical ranks for the third table. For each table all deletion masks and all unit-increase masks were tested. Across 1,024, 32 and 64 cases respectively the failed labels exactly matched those with changes at marked cells. Raw passes numbered 4, 8 and 8. Some deletions still lose visible reach. The probes and edits are simulations from the tables. This is not validation of the Rust evaluator for arbitrary continuations.

Guarded op 3275 from 60be875a976bbb1bc3e6aff3438129d530b6aff99d0093c0197d1615d075085d to 8cbdfd5e499486f1e187c3b5f8e29c09d29ff3cde4b06be3f56b45e715cbcffb passed the format gate and controls but failed theorem inventory before the clean build. The draft name Cells.cover collided with the earlier Victory declaration. Renamed to attainInputs, imported Victory, qualified Guarded.greatest and linked the two definitions by usedActive. The first logs and failed revision are preserved. No weakening of the audit.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3276 from 8cbdfd5e499486f1e187c3b5f8e29c09d29ff3cde4b06be3f56b45e715cbcffb to 9b6e0cf7b49fbda1da4cdea4f15d524fa9e725751fa76ddbaf01667342a7c5d6. Sync and all 492 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 410 modules, 2,118 theorems. Dependencies overlap, propext 1,989, Classical.choice 1,796, Quot.sound 1,878, 127 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cells/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cell_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9b6e0cf7b49fbda1da4cdea4f15d524fa9e725751fa76ddbaf01667342a7c5d6 research/lean)" vepo check

Next characterize common equivalent worsenings and the possible rational interpolations when used cells differ.
