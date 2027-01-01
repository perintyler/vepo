# Equivalence by eliminating impossible operands

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Executable decision

Envelope.Support.run takes a visible input list, two target lists and two optional natural distance tables. Entries outside their listed rectangles are ignored. It returns none for an unsupported instance, some none for accepted equivalent histories, and some (some w) for a disagreement. HornData.runLaw and runWitness prove the positive and negative decisions against Substitutable, including arbitrary legal separating extensions. The last case directly certifies different exact old results, which may differ only by score. The returned old word need not itself change the raw ID. The earlier score probe preserves arity. The checker requires a zero diagonal, visible incomparability, no off-diagonal zeros and finite distances at most two. Missing cells are allowed.

No enumeration of supports or words is needed. For one target i on the left begin with every input reaching i. For a rival j on the right let E be the inputs where j is missing or more costly. If no surviving input belongs to E, discard any surviving x where j is strictly cheaper or j has earlier or equal rank. Iterate simultaneously for the original input list length. A mixed survivor set certifies a counterexample. Test each left target, then reverse the roles.

With one Boolean per included source, each forbidden x contributes the implication “include x only if some member of E is included.” These are dual Horn clauses. Complementing the variables gives ordinary Horn propagation, related to [Dowling and Gallier](https://www.sciencedirect.com/science/article/pii/0743106684900141). The reduction from ranked costs and the constructive arity certificate are the relevant steps here. The simple repeated scans in Lean take O((L+R)²(d+1)³) table probes and comparisons for d inputs and L,R targets with constant-time table access, including repeated loss checks. List membership in restricted tables adds at most a linear factor in the target counts. The runtime account assumes explicit finite data. Lean proves functional correctness and the output length, with no cost semantics for functions supplied by callers.

## Why it works

Denies means that no common right candidate is lexicographically at least as good as the given left candidate. It does not require the latter to be the optimal left candidate. If a separating mixed word still fits in the current set, a lossless rival on the current set is reachable and no worse everywhere on the word. It must tie at every used input and have later rank, so no input of the word can be removed. HornStep.contains proves survival even without Flat. Peel.settled proves stability by the length bound on strict shrinks.

At a mixed fixed point, charge one occurrence per surviving expensive source and one plus their count per surviving cheap source. Any rival matching that score and rank would have to be lossless throughout, contradicting the fixed point. HornWitness.sound gives a word of exactly the surviving support with length ≤ d+floor(d²/4). Thus for each fixed i, whenever a separating support exists, the algorithm finds the greatest one by inclusion. This need not be a shortest witness. HornCompare.greatest, compareSome and compareNone combine survival, witness construction and two-way transfer. Single-source words agree by the diagonals. The result compares exact score and rank including absence. HornData then applies the finite-table history theorem.

## Controls and review

A fresh Sol independently suggested a more general greatest-support procedure using rational linear feasibility with repeated support refinement. That proposal motivates the next experiment. A second fresh Sol confirmed the scope in three read-only commands including the runtime caveat. Inference costs unknown.

horn_control.py replays the actual Lean algorithm. All 6,561 pairs with two visible sources and two hidden targets, plus 2,187 comparisons at three sources, agreed with direct enumeration through the certified cutoff. The checker independently rescored all 7,684 witnesses. A chain of successively available rivals left three inputs after one pass and one at stability. At distance three the target (2,2) with earlier rivals (1,3) and (3,1) survives the raw elimination. It cannot win since the rivals require opposite strict count inequalities. The validated entry point rejected that instance.

The disposable Vepo fixture extracts the five sorted sink profiles by BFS and supplies those and the visible diagonal to Lean with source roles aligned. Its returned word [5,6,7,8,7,8,7,8] has multiplicities (1,1,3,3), matching the verified eight-operand boundary. Only the projection goes into Lean. Extra ancestors are outside the declared data rectangle. This is a correspondence check, with no claim of proving Rust or validating its entire hidden graph.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3246 from 103f948d7c2cc8dd272a353e3377a1ed3168feb3ba8b852a600f07bb666bc7f6 to 86a0333a98dd01ace6fa8777237c6c43563a8bc571fe7552e6dddbcb275fa44f. Sync and all 410 paths verified at full ID by bytes and mode. Usage showed no recurring Vepo failure. Configured formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-horn/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/horn_control.py
    CHECK_CHANGED_FILES="$(vepo ls 86a0333a98dd01ace6fa8777237c6c43563a8bc571fe7552e6dddbcb275fa44f research/lean)" vepo check

Next establish whether rational linear feasibility suffices at arbitrary distance, while retaining missing entries and the shared tie order.
Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,743 theorems in 339 modules. 107 axiom free, others within propext, Classical.choice and Quot.sound.
