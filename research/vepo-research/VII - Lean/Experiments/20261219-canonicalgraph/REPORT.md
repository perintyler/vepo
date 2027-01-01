# Exact components of directed unit histories

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Use the same visible natural IDs and lexical order for two graphs, with visible IDs and edge endpoints below a common finite cut. Rewire.row uses all directed unit walks, including the empty walk. Marks I E i j n records a visible source i participating in some word of length at least two won by j, together with shortest length n from i to j. Equality includes the domain. Rewire.connected says that equality of Marks alone is equivalent to a finite chain of one-outgoing-row changes preserving the Round 2 Pure answers. Rewire.observer implies full substitution for every legal separated future, including ordered maximal inputs and absence. Rewire.finiteTrack realizes the chain with one finite enlarged cut and full substitution at each step. Rewire.acyclicTrack keeps acyclic endpoints connected through DAGs. Earlier edgedag refutes using substitution alone.

Necessity is the local invariant. For sufficiency give every visible source i a private chain with helper at depth a assigned i+B*a. Install an exit at depth n−1 for every positive marked distance n. Zero uses the empty path. In the union with either original graph each walk projects to an original walk by taking residues modulo B and accounting for endpoint depths. For words of original inputs the projected cost cannot increase and the projected ID cannot be larger. Every old winner is retained whenever the old graph or the canonical graph is contained in the intermediate graph. Projection also rules out new cycles on DAG inputs. Sweep one outgoing row at a time to the union, then to the canonical graph, and reverse on the other side.

A fresh Sol proposed separate paths for the marked pairs. Sharing prefixes per source is sufficient. Independent Sol review checked the finite-cut quantifiers and allowance of no-ops. Costs unknown. The theorem permits fresh auxiliary IDs in the old graph. Connectivity at a prespecified smaller cut remains a separate question.

Compare [incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at abstract level and [reconfiguration](https://arxiv.org/pdf/1404.3801). Our question adds the Round 2 lexical observer across all multiplicities to the intermediate-state constraint. No claim of novelty, shortest schedule or computation time.

## Finite evidence

spine_control.py reads Lean slot and pool values and runs 531 schedules on every directed relation through three IDs, including empty, loops and cycles. Thirty endpoints are DAGs. It takes the first up to two IDs as visible and forms marks from words of lengths two through six up to permutation. On that finite probe set every intermediate gives the same winner and total. The DAG cases stay acyclic. Moving an exit one level early changes the sum from two to one. The disposable native fixture checks parents, lexical ranks and maximal absence. Fresh old IDs, walk rows and the intermediate histories are model assumptions. The script does not certify Vepo graph mutation or the infinite set of words.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3354 from 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 to c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d. Sync and all 719 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 605 modules and 2,860 theorems. Dependencies overlap, propext 2,703, Classical.choice 2,483, Quot.sound 2,576, axiom-free 155. Canonicalgraph and rewirebound share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-canonicalgraph/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/spine_control.py
    CHECK_CHANGED_FILES="$(vepo ls c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d research/lean)" vepo check

Next bound IDs and rewrites.
