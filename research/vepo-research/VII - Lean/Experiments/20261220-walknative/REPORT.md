# Concrete Vepo graph results checked by the kernel

WalkBundle.submit rejects ambiguous outer records, including duplicate source IDs with different list order, and invalid or missing required sheets. Unused sheets are checked for outer consistency only. The disposable fixture uses independent unary edits and incomparable binary appends. A read-only transaction extracts the edges, the script compares every parent multiset to the construction, sorts fixed-length hexadecimal IDs, compares the resulting order to byte order and proposes distances and reports. The runner generates explicit Lean decisions using decide +kernel and checks the printed axiom inventory.

WalkSnapshot.lean freezes ten closed equalities from trace.log, with full rank-to-ID correspondences in SNAPSHOT.json. Five graphs had 31, 35, 27, 21 and 23 edges. Winners in case order were (1,15), (22,16), (9,12), (5,6) and (2,8), as (rank,cost). All inputs remained maximal. Each altered sheet omitting a source self-entry was rejected. All ten equalities were axiom free. The universal theorem connects accepted outputs to walk semantics and has its own printed axiom report. A new fixture may reorder IDs or change the undoubled tie.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope, prior work and audit

A supplied edge (x,y) is directed from child x to parent y and costs one. AuditWalk.Walk includes zero length at every ID. Missing edges are absent in this graph. All costs use natural numbers. Arithmetic and proofs cover repeated edges and cycles. This is a mathematical generalization of the released finite old DAG, with the same arity convention and first-occurrence ordering for maxima. The history relation exposes only rows selected by the stated common interface. Lexical rank is represented by natural order.

[Christine Rizkallah, Certifying Algorithms and Verification, §2](https://d-nb.info/1077007035/34#page=42) explicitly notes that positive weights need no witness beyond distances. The predecessor and triangle argument is established prior work. This implementation specializes to unit weights, accepts arbitrary sparse ID pairs and connects the proof to ordered reduction, repeated words, the released history invariant, failure and the earlier stable probes. No novelty claim for shortest path verification.

A fresh Sol challenger independently identified the source, closure and tight incoming checks, the five-cycle multiplicity control and joint extract omission hazard. A separate Sol inspected the types, including the exact-list restriction on repeated outer sheets and the nonempty premise for profiles. Reviews charged once at M308, inference costs unknown. The guard found the preexisting WalkCheck module and we used WalkVerify instead, preserving the ordered DAG enumerator. The first fixture reread treated a literal backslash and n as a newline. The amended reader matches the previous fixture bytes. Recovery is recorded in 20261220-walknative with marker-first.log.

The trusted inputs remain edge extraction, snapshot identity, ID ordering and requested source positions. In particular, dropping both an edge and the newly reachable endpoint's row can leave a valid certificate for a different graph. Reduced and raw answers computed here describe the formal graph. CLI tests check native data, with no proof of Rust control flow, deletion safety, memory costs or implementation speed.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3649 from 582d62caa46eae5556ba50ee8866659bb1d84216edc8bc581e1e41507ab86ba5 to 6895e8ff01045df4c8515c2d3174e40156ac3d1b5df3e8b0be6225195ffa0983. Sync and all 1907 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The WalkSnapshot closure rebuilt 142 modules with 657 named theorems under warnings as errors. Axiom counts overlap, with propext 601, Classical.choice 560, Quot.sound 579 and 56 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-walknative/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.AuditWalk.Snapshot.result0
    python3.13 -B research/lean/walk_controls.py walk_native_control
    CHECK_CHANGED_FILES="$(vepo ls 6895e8ff01045df4c8515c2d3174e40156ac3d1b5df3e8b0be6225195ffa0983 research/lean)" vepo check

    python3.13 -B research/lean/walk_controls.py

Next characterize what incomplete edge information can certify using lower and upper graphs.
