# One fixed length suffices for bounded comparison

ForkProbes.sparse needs only UnitRows, two distinct visible IDs, invisible i below B and k at least two. Each ordered pair x,y of distinct ports supplies x followed by k−1 copies of y. All these probes selecting i at total k is equivalent to exact agreement on every visible word from two through k. The unit row axiom permits arbitrary sets of attainable natural lengths with zero self and only self at zero.

A hidden rival pays at least one per occurrence. To tie it must have unit cost from every source in the word. A visible rival y must pay for at least one different x. The probe gives y all possible remaining self copies. criterion states the sharp check. An x-to-y distance equal to k passes if i precedes y and fails if y precedes i.

Across 256 three-port graphs, 92160 tested words and 1024 graph and length checks matched the probes. Pairs alone passed 36 cases that failed at a longer length. The draft control expected bare option output. The actual parenthesized printer output was used after checking the same value.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Model, prior work and review

Match Round 2 Algebra's score, ID and absence on every visible word of length at least two. Edges are unit cost in the parent direction, self has cost zero and repetition is allowed. The equivalence bridge to legal extensions uses full, covering maxima and winners. The restricted model has at least two distinct visible IDs below B. Each proposed i is invisible, at most B. Below B every visible vertex points to i, otherwise the model is edgeless. The actual graph can have cycles, repeated edges and larger IDs.

Foundations' distinguishing inputs here form a fixed set of words. Possibility's class key is the matching label, if one exists. Computation can reuse one generated shortest path table across the structural tests. The declarations make no runtime promise. [Mulder and Novick](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=1) study repeated profiles and sum-of-distance minimizers on median graphs. This synthesis treats directed, possibly disconnected graphs and rank-resolved ties. It gives a sparse test specifically against a fixed fork or empty model. General two-history comparison remains a separate procedure.

A fresh Sol challenge independently gave the two distance inequalities, the fixed-length ordered probes, and a prospective hidden-count bound. A fresh Sol type audit confirmed the ten modules' scopes. Both reviews recorded at M363, inference cost unknown. Shortest here means among visible words with repetitions comparing both ID and total, including absence. Packet length, arbitrary extension cost and native operation count are outside this result. See FORKCLASS.md.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3671 from 26a34d02faf846bb32bd4ed15b987e08d9933a4cab9ff49598c6c4e4ac965f67 to c9b6f412b14afb8626ac78ac7335f722e01777f1f49975e088fab975a0544bd1. Sync and all 2102 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkclass_controls.py fresh snapshot rebuilt the ForkShortest closure, 454 modules and 2076 named theorems under warnings as errors. Axiom counts overlap, with propext 1972, Classical.choice 1811, Quot.sound 1891 and 104 axiom free. All five controls passed in the same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forklocal/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkClass.complete
    python3.13 -B research/lean/forkclass_controls.py forkclass_sparse_control
    CHECK_CHANGED_FILES="$(vepo ls c9b6f412b14afb8626ac78ac7335f722e01777f1f49975e088fab975a0544bd1 research/lean)" vepo check

    python3.13 -B research/lean/forkclass_controls.py

Next characterize the unbounded and edgeless cases.
