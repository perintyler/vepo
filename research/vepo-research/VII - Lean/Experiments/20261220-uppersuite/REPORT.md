# One threshold per winning label

SuiteBatch takes a findWord witness for each visible source and chosen candidate if one exists. Their concatenation still wins at that candidate by additivity of the order. batchLaw identifies its support exactly as visible sources on which this candidate can win in some word. SuiteComplete emits one nonempty batch per such label, with no repeated labels (labelsUnique). complete combines passLaw with the upper cell criterion. SuiteStable.finiteStable realizes a list of at most the number of supported targets after any prescribed cut, accepting exactly substitutable subgraphs for all permitted policies. Its public type is existential. The executable component produces word, target and threshold. No bound on total letters is asserted.

Ten reference lists produced 22 executable tests. Python rescored them on 39 subgraphs and compared all words through length four in these fixtures. With ports 0,2 and reference 2→0, 2→1→0, both the two-edge route alone and the empty graph fail the mixed threshold and preserve self tests. They disagree on [0,2], which costs two in the former and is absent in the latter. This refutes arbitrary pair identification.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Contract and review

Round 2 Algebra's old rows are expose ids es, the lengths of unit walks from visible sources. Candidate scores add with multiplicity and use fixed natural ID ties. Equivalent compares scored Best on every such visible word of length at least two, including absence. Substitutable uses the separated continuation model and ordered maxima, raw and reduced answers. The reference is a checked upper book, the fault domain all edge subsets on that common interface, allowing even cyclic lists. Foundations' separating continuations become finite positive tests relative to a fixed reference. For Possibility the full vector only recognizes the reference class, so a general complete key cannot be inferred. For Computation this supports testing reuse of that one class under the earlier error and weight premises. No operational speed claim.

[New Fault Domains for Conformance Testing of Finite State Machines](https://drops.dagstuhl.de/storage/00lipics/lipics-vol348-concur2025/html/LIPIcs.CONCUR.2025.34/LIPIcs.CONCUR.2025.34.html) studies test completeness relative to a fault domain for Mealy machines. Here a candidate history graph is static. We specialize to deletion, all word lengths and scored observers and concatenate common-winner witnesses. We use our prior RangeReplay, Winners and Ballot results. No general novelty claim.

Fresh Sol independently gave a per-cell suite and the shortcut counterexample. We subsequently joined by winner. An independent Sol type audit confirmed the distinction between Test data and existential stable realization, unlimited word length in the signatures, and masking limits. Both charged once at M318, inference costs unknown. The control reader initially expected flat triples. Lean emits nested pairs, preserved in uppersuite/first.log and handled by the current parser. All scripts use deterministic inputs except disposable IDs. Snapshot fidelity, extraction completeness, ID order and Rust behavior remain external.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3653 from 208a6cbaa7b77fd55ade71428795297b051ddb97b61cb89051345a4938498a6a to fa476896d666f9e88ab7bc8c4e3ff59350eba5aab2de0b32c260d66a7d445d44. Sync and all 1938 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The SuiteMask closure rebuilt 158 modules with 711 named theorems under warnings as errors. Axiom counts overlap, with propext 657, Classical.choice 614, Quot.sound 634 and 54 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-uppersuite/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.Conformance.staticMask
    python3.13 -B research/lean/suite_controls.py suite_batch_control
    CHECK_CHANGED_FILES="$(vepo ls fa476896d666f9e88ab7bc8c4e3ff59350eba5aab2de0b32c260d66a7d445d44 research/lean)" vepo check

    python3.13 -B research/lean/suite_controls.py

Next extract an explicit failing test from the upper table.
