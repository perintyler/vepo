# Bounding IDs and outgoing changes

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rewire.quadratic uses the same marked triples, walk model and separated future equivalence as canonicalgraph. For endpoints with all edge endpoints and visible IDs below B, equal marks are necessary and sufficient for Steps at cut B² with 2B² counted moves. All intermediate graphs remain acyclic if both endpoints are acyclic. Identity is legal, so the count is an upper bound on actual outgoing-row changes. The ID cut is numerical. Sparse names may make B much larger than the number of participating vertices.

Rewire.short proves every finite shortest distance starting below B is strictly less than B by extracting a duplicate-free list and comparing it to range B. Use L=B−1 with natural subtraction. Canonical arcs originate below B*L. Old arcs originate below B. Rewire.countSpine therefore needs only B*L additions of rows followed by B removals of rows per side, including any no-ops. The pool size B+B*L equals B² even for B=0 and B=1. This improves our planned four sweeps of the whole pool.

A fresh Sol suggested tightening the count by charging the rows with possible changes and proposed a separate edge count. The independent type audit confirmed the cut and move indices. Individual edge complexity remains open here. Costs unknown.

Compare [incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at abstract level and [reconfiguration](https://arxiv.org/pdf/1404.3801). Our question adds the Round 2 lexical observer across all multiplicities to the intermediate-state constraint. No claim of novelty, shortest schedule or computation time.

## Finite evidence

spine_control.py reads Lean slot and pool values and runs 531 schedules on every directed relation through three IDs, including empty, loops and cycles. Thirty endpoints are DAGs. It takes the first up to two IDs as visible and forms marks from words of lengths two through six up to permutation. On that finite probe set every intermediate gives the same winner and total. The DAG cases stay acyclic. Moving an exit one level early changes the sum from two to one. The disposable native fixture checks parents, lexical ranks and maximal absence. Fresh old IDs, walk rows and the intermediate histories are model assumptions. The script does not certify Vepo graph mutation or the infinite set of words.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3354 from 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 to c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d. Sync and all 719 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 605 modules and 2,860 theorems. Dependencies overlap, propext 2,703, Classical.choice 2,483, Quot.sound 2,576, axiom-free 155. Canonicalgraph and rewirebound share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-rewirebound/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/spine_control.py
    CHECK_CHANGED_FILES="$(vepo ls c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d research/lean)" vepo check

Next test whether spare IDs are necessary.
