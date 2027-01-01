# Shortest edge changes within a distance table

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Fixed.shortest assumes two graphs realize the same table from all listed inputs to all B targets with no other edge endpoints. It supplies a Schedule with those same distances at every state. The changed edges occur exactly once each, precisely the symmetric difference. Every schedule needs at least that many changes. With both endpoints acyclic the whole path is acyclic. Fixed.toggles transfers every step to a Round 2 observer-preserving edge move, via identical input table and full separated-future substitution. Repeated labels, empty sources and absent distances are allowed.

Choose a differing incoming column with minimal target ancestor count. All earlier columns already agree with the destination. Add a missing destination edge first. A cycle would return through the settled earlier region, contradicting destination acyclicity. Delete surplus edges once all intended predecessors are present. This makes one fewer disagreement. Sol independently proposed the topological schedule. A separate audit confirmed the conditional DAG and exact membership guarantees. This is an existence proof using classical choices. Distances here are stronger than matching the winning ID and cost alone.

Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown. Compare [reconfiguration](https://arxiv.org/pdf/1404.3801) with our distance-preserving Hamming paths.

## Finite evidence

fixedgraph_control.py exhausts all 512 three-ID relations and independently traverses from two sources. It compares 81 table cases against the 25 realized tables, checks the greatest graph by union, and tests the four-ID obstruction. Across zero to two listed sources, direct search on loop-free graphs and replay of the ordered schedule checked 2835 pairs, including 401 in DAG mode of which 185 had cyclic unions. The disposable native control checks parent relationships, lexical ranks and maximal absence. The synthetic graph tests give no general Rust guarantee.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3378 from ec89f0416af815d41cc52aa7c1c3073a8a3fcdddaac4db8a96bd8e49b689de87 to 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991. Sync and all 790 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 668 modules, 3,085 theorems. Dependencies overlap, propext 2916, Classical.choice 2684, Quot.sound 2786, 167 axiom-free. Fixedreal, fixeddag and fixedacyclic share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-fixeddag/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fixedgraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991 research/lean)" vepo check

Next decide DAG feasibility.
