# Decide exact directed distances without new IDs

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Fixed.Real requires all visible IDs and all edge endpoints below B. It fixes every shortest distance from a listed source to every target below B, with none for absence. Fixed.criterion is an equivalence. Zero is exactly the diagonal on each row. An edge is Allowed when it stays inside the box and every source reaching its tail reaches its head at most one step later. Every positive distance must have a predecessor at distance one less. Necessity uses a last edge. Sufficiency follows by induction downward on each finite distance, then propagation of lower bounds along arbitrary walks. Fixed.maximal proves that all allowed edges together give the greatest realization whenever any exists. Fixed.checkLaw verifies the Boolean test. Fixed.tableSame transfers the realized table to the Round 2 separated future observer including repeated words and absent results.

Sol supplied the four-ID obstruction. Rows (0,∞,1,2) and (∞,0,1,∞) at sources 0 and 1 force a 2→3 edge that violates the second row. Fixed.gap proves a faithful DAG exists with auxiliary IDs but no boxed graph can do it. A separate type audit confirmed scope. The draft name FixedLaw collided with a prior module. A pre-copy guard retained the original. The new module is FixedCriterion. All imports replay together.

Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown.

## Finite evidence

fixedgraph_control.py exhausts all 512 three-ID relations and independently traverses from two sources. It compares 81 table cases against the 25 realized tables, checks the greatest graph by union, and tests the four-ID obstruction. Across zero to two listed sources, direct search on loop-free graphs and replay of the ordered schedule checked 2835 pairs, including 401 in DAG mode of which 185 had cyclic unions. The disposable native control checks parent relationships, lexical ranks and maximal absence. The synthetic graph tests give no general Rust guarantee.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3378 from ec89f0416af815d41cc52aa7c1c3073a8a3fcdddaac4db8a96bd8e49b689de87 to 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991. Sync and all 790 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 668 modules, 3,085 theorems. Dependencies overlap, propext 2916, Classical.choice 2684, Quot.sound 2786, 167 axiom-free. Fixedreal, fixeddag and fixedacyclic share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-fixedreal/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fixedgraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991 research/lean)" vepo check

Next price graph edits within one table.
