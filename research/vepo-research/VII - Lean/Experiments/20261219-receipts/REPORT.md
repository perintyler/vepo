# Atomic erasure with shared successful labels

2026-12-19. Independent derivation after verified Round 4. Round 5 became available during this work. Its Possibility report (SHA-256 b910fe5a3c6848a8f144c10223e9ad0294c7c56332d14c6c5958ef13ca038c0d) was verified and read after the proofs and small checks, before freeze. The paired result independently corroborates that release. Round 4 Foundations (85057c724e081111030b5f70d68116f46c2378372679e87ce85c5d8a4ff7e479), Possibility (35f6d25b8d8f9574c93a688a4893a4986ffa530eb71ac1c42dc2e1c6a325f621) and Computation (f97dba27c20814d08a02426eec6da6815157cc8425d772be4442b26dbc626cd1) supplied the contracts. Exact manifests and dependency hashes in EVIDENCE.sha256.

## What is checked

Receipts.lean models one persistent unavailable set f from any allowed family and arbitrary fixed Boolean values on known complete keys. Each request gives anonymous erasure if it touches f. Otherwise it reveals all requested values. The goal is the exact unavailable set and all readable labels. No diagnostic attribution, unknown dependencies, path metadata, later acquisitions or timing observations. The request itself is known, so returning false outside the successful request loses no information.

* fixed proves recovery iff erasure patterns separate the allowed unavailable sets and, in every allowed state, a successful request covers at least one representative of each readable key. Necessity uses identical all-zero labels and flipping exactly one uncovered key. This includes arbitrary multiple failures and separated status families. It specializes to the released code criterion with zero or one loss.
* adaptive proves the same criterion locally along **every actual branch** of a deterministic full-depth tree. Status separation compares the actual mask against every other allowed mask on that branch. The transcript lemma justifies comparing a second world on queries chosen by the first. Omitting a successful representative leaves a single-key flip undetectable. A check of one arbitrary branch alone cannot certify an arbitrary label-dependent strategy.
* Words.lean counts length-q mixed binary words by direct enumeration, removing the two constant words. Capacity.lean upper proves that for positive q, at least two paths, absence or one loss, every duplicate-free path list has length ≤2^q−2. Fix zero labels. Erasure bits determine the transcript. A loss must differ from absence and must leave a clear test because a readable key survives. This injects paths into mixed words. For a single path the all-erased outcome can be terminal.
* Alias.lean pairs each mixed word with its complement. paired and distinct prove these are exactly two-member classes. Query coordinates. Each loss erases its own incidence pattern. At least one clear column remains, containing one representative of every pair. pairedRecovery and attain prove fixed and adaptive recovery at this size. For q=1 the constructed path type is empty. The nontrivial sharp bound starts at q=2. The release additionally assigns surplus paths for preassigned larger classes. The checked lower construction chooses pairs and does not formalize that assignment algorithm. No assertion of the independent-label capacity or the multi-target receipt theorem.

This builds on [Dickson's separating systems](https://www.sciencedirect.com/science/article/pii/S0021980069800116) and [separable versus disjunct matrices](https://arxiv.org/pdf/1902.06002). The additional obligation is successful coverage of label classes, which can be weaker than individual path isolation. The general adaptive branch criterion goes beyond the paired example. No priority claim.

## Evidence

Fresh Sol independently derived both bounds and the general fixed criterion. Another fresh Sol audited types and identified the one-path exception and the difference from independent-label and multi-target channels. Costs unknown. Early Lean drafts failed on comment placement and truncated subtraction. Clean replay uses only propext, Classical.choice and Quot.sound as recorded. The bounded transcript oracle erasure.py checked 81,920 three-path designs over every key partition and allowed family with two ordered tests. Complement designs through four tests passed. Independent labels or admitting the two-loss pattern {0,1} breaks those designs at q≥3. A stable future read cannot alone identify a past transient loss.

**Implementation tested separately.** native.py uses identical inert Python bytes, language and mode in pairs on six paths. Three queries per pinned revision tested seven states with zero or one absent file. The clean CLI returned parse_error with complete files and exit 1 on readable batches containing malformed syntax. A missing path produced unavailable with a named error, exit 2 and no file rows. Nine of the 21 vectors were suppressed. The decoder discarded all diagnostic names before computing missing identities. It used one representative per pair from successes, then checked every prediction against 42 independent singleton requests on the same IDs. All matched, including issue, language, digest and executable flag for readable files. The label in Lean is Boolean. Equality of richer fields is a fixture observation. No diagnostic-string reconstruction, parser count, transient failure simulation, aggregate command suppression or saving in required acquisitions follows. Known contents are a fixture input. This is a private test independent of the Director's native work.

## Replay

Slot 29, owner ~/repos/vepo, vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Parent 89948867f997afea3258f3c4e5ce90cd65efd6885d0fb67fa57b7ab5af1198d0, saved c82b2b77516fe29b02ac1e59d7573541506c01f6c5bc24efc3d90e9ebfaceafe. 31 research paths read at the ID with identical bytes and nonexecutable modes. Clean CLI and MCP 2bb27f6. Same pinned Lean 4.37.1. Deterministic Python 3.13, no seeds. Fresh IDs vary and are in native.log. Configured check selected format only, no Rust tests. Inherited lockfile warning. From the assigned Slot

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 4
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 5
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-receipts/EVIDENCE.sha256"
    PROOF_ROOT="$PWD/research/lean/Proofs" bash research/lean/replay.sh History Shared Words Receipts Capacity Alias
    python3.13 -B research/lean/erasure.py
    python3.13 -B research/lean/native.py
    CHECK_CHANGED_FILES="$(vepo ls c82b2b77516fe29b02ac1e59d7573541506c01f6c5bc24efc3d90e9ebfaceafe research/lean)" vepo check

Next. If the partition is hidden but constrained, can all legal partitions individually pass the coverage test and yet a shared decoder fail?
