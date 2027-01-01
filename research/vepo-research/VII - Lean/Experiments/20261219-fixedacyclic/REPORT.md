# Certify both feasibility and failure of exact DAG realization

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Fixed.acceptsLaw characterizes existence of a boxed DAG realizing every listed distance and absence. Validate the metric and start with no ready IDs. Each vertex needs, for each positive distance, a legal incoming edge from an already ready vertex one step closer. Fixed.enabled proves completeness by counting ancestors. The process stabilizes by round B. Fixed.supply constructs a realizing DAG by admitting legal arcs from strictly earlier rounds. As in fixedreal the realized table preserves the full Round 2 separated observer by Fixed.tableSame.

For metric-valid rejected tables, Fixed.witness returns a nonempty residue. Each member has some positive demand whose permitted tight witnesses all belong to this set, including the case of no witnesses at all. Fixed.reject proves any such blocked set rules out a DAG. An invalid metric can fail earlier. Sol supplied the table on three IDs with rows (0,∞,1) and (2,0,1). Fixed.separation proves ordinary fixed realization plus antisymmetry on visible IDs fails to guarantee a DAG, since 0→2 and 2→0 are forced. A fresh type audit confirmed the validity restriction on the certificate.

Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown.

## Finite evidence

dagbuild_control.py exhausts the 512 three-ID graphs by independent traversal. It tests the empty box and all 81 pairs of rows with self zero and other entries one, two or infinity. It checked 14 constructed DAGs and 43 blocked certificates separately from invalid tables. The disposable native control checks parent relationships, lexical ranks and maximal absence. The synthetic DAG tasks do not certify Rust.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3378 from ec89f0416af815d41cc52aa7c1c3073a8a3fcdddaac4db8a96bd8e49b689de87 to 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991. Sync and all 790 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 668 modules, 3,085 theorems. Dependencies overlap, propext 2916, Classical.choice 2684, Quot.sound 2786, 167 axiom-free. Fixedreal, fixeddag and fixedacyclic share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-fixedacyclic/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/dagbuild_control.py
    CHECK_CHANGED_FILES="$(vepo ls 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991 research/lean)" vepo check

Next certify graph transitions between tables.
