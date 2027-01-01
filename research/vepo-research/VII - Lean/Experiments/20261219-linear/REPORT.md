# A linear label budget for graph reconfiguration

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Linear.linear and Linear.iffChain give both directions at total label bound 4B. For directed unit graphs boxed below B with any fixed visibility predicate, equality of Marks, existence of any Chain of outgoing rewrites preserving Pure, and existence of a single-edge Toggles path below 4B are equivalent. Marks record a source occurring in a winning word together with the target and their shortest distance. Pure compares the lexical winner and sum or absence on all visible words with repetitions of length at least two. Toggles requires full Round 2 substitution for every change under separated extensions. If both endpoints are DAGs every intermediate graph is a DAG. Linear.spareBound bounds the previous executable optimum by min(3B,B²−B) on success. This proves an upper bound on the labeled universe. The saved solver still uses the earlier quadratic cutoff.

Clone each endpoint in its own higher block of B labels. Keep original visible sources as entry points and originals as exits. Transfer one target at a time. A third block temporarily accepts entries only from sources marked at that target. It preserves the required routes while we disconnect one set of exits and install the other. Visible-to-visible segments transfer at no greater cost in either endpoint. The last segment into a temporary exit starts at a marked source, so it transfers as well. For any candidate target all costs are bounded below by one endpoint column, projected to an ID no larger. Winning routes survive. A cycle would project internally or return positively to a visible source. Edge serialization follows from the earlier Track theorem.

Sol checked the mixed-graph invariant and suggested separating visible exits. The proof handles all targets uniformly. Fresh type review confirmed the conditional DAG property. No bound on edit count, runtime or sharp constant. Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown. Compare [reconfiguration](https://arxiv.org/pdf/1404.3801) with our label budget and repeated-word constraint.

## Finite checks

Shared lineargraph_control.py reads the fifteen-ID counterexample parent lists from Lean. It also reads every two-ID directed relation including loops and checks Planner.hit for each target with zero, one or two visible sources. Independent BFS and probes of lengths two through seven check answers and marked triples, with the cyclic and empty controls. The Python staged construction replays 9578 individual edge changes across 266 endpoint pairs, including eight DAG pairs, checking the ID cap, answers, marks and conditional acyclicity throughout. Opening all exits in the adversarial case changes absence to target 0 at price four. The staged handoff retains absence. These are bounded checks of a separate implementation. Disposable native Vepo checks cover parents, rank and maximal absence. No Rust certification.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3391 from b4f94756399cef97b784eb60a40009ae4a024dffa3ce89533665fd6368716cde to c1e403107504eb3bf8673130f58b85f7963a1bb4de67637fdfa1ffb3013482e9. Sync and all 825 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 700 modules, 3,207 theorems. Dependencies overlap, propext 3030, Classical.choice 2790, Quot.sound 2896, 175 axiom-free. Linear and overlap share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linear/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/lineargraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls c1e403107504eb3bf8673130f58b85f7963a1bb4de67637fdfa1ffb3013482e9 research/lean)" vepo check

Next refute unrestricted overlap.
