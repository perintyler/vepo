# Why opening every exit can fail

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Linear.Overlap.conflict gives two DAG inputs on fifteen IDs with equal marked triples and full Round 2 separated-future substitution. Mixing both shifted layers with all original exits fails that substitution. The lexical first sink 0 wins at price four on [5,6] in both inputs by tie. But [7,8] has no common target in either input. Giving both copies their exits creates a common route pair to 0 at price four. Existence of a mixed optimum suffices for the contradiction.

Pure and stable cover all word lengths and repeated labels in the stated domain. Whenever 0 is feasible and 7 or 8 occurs, a pair of competing sinks together costs strictly less than twice the price at 0. Thus the changed distances cannot participate in a win. The all-exit construction combines unmarked options for an active target. This refutes that specific simplification. It leaves open two-copy constructions that selectively suppress exits or entries.

Sol independently checked the multiplicity cases. A separate type review stressed that the conjunction certifies DAG status for the inputs. The mixed DAG property is separately checked by the finite traversal. Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown. Compare [reconfiguration](https://arxiv.org/pdf/1404.3801) with the extra Round 2 substitution constraint.

## Finite checks

Shared lineargraph_control.py reads the fifteen-ID counterexample parent lists from Lean. It also reads every two-ID directed relation including loops and checks Planner.hit for each target with zero, one or two visible sources. Independent BFS and probes of lengths two through seven check answers and marked triples, with the cyclic and empty controls. The Python staged construction replays 9578 individual edge changes across 266 endpoint pairs, including eight DAG pairs, checking the ID cap, answers, marks and conditional acyclicity throughout. Opening all exits in the adversarial case changes absence to target 0 at price four. The staged handoff retains absence. These are bounded checks of a separate implementation. Disposable native Vepo checks cover parents, rank and maximal absence. No Rust certification.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3391 from b4f94756399cef97b784eb60a40009ae4a024dffa3ce89533665fd6368716cde to c1e403107504eb3bf8673130f58b85f7963a1bb4de67637fdfa1ffb3013482e9. Sync and all 825 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 700 modules, 3,207 theorems. Dependencies overlap, propext 3030, Classical.choice 2790, Quot.sound 2896, 175 axiom-free. Linear and overlap share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-overlap/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/lineargraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls c1e403107504eb3bf8673130f58b85f7963a1bb4de67637fdfa1ffb3013482e9 research/lean)" vepo check

Next bound necessary additional labels.
