# Exactly when an extension is graph union

Assume the printed edges are exactly the parent relation with fresh sources. EmitExact.matchesLaw compares every endpoint and exact walk length from each visible or fresh start. Equality holds iff three conditions hold.

1. Every parent from a fresh source outside the original interface is visible or fresh.
2. Such a source already lists every old outgoing edge among its parents.
3. Every old walk from a visible source ending on a fresh vertex can be prolonged by each parent step to an abstract path of the resulting length and endpoint. That abstract path may use a different route.

Necessity tests lengths zero and one and the prolonged old walks. Sufficiency follows by appending edges to abstract paths, using those cases for self and old rows. Under legality and separation only condition 2 remains (EmitScore.separated). exactScore and sameMaxima then transfer scores and ordered maxima.

The exhaustive two-vertex controller iterated all paired endpoint states to repetition on 1,600 systems including overlapping interfaces, 947 exact. Initially it permitted a zero abstract self path at hidden 0 from a fresh 1 with parent 0 and empty interface. The corrected active set is restricted to fresh or visible endpoints. That case remains a negative control. With one visible 0 and fresh 1, old 1→0 and no parent violates recovery. Old 0→1 with parent 1→0 introduces an extra length-two walk.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Contract, scope and review

Algebra's fixed interface is visible ids, with old walks from visible sources (expose). Extension.fresh and parents provide the new steps, and Path permits an extension prefix followed by an old walk. Edge pairs list child then parent. Scored observations count every occurrence and use the smallest natural ID for tied totals. The generalized correspondence result allows cycles. The compiled requests use legal separated extensions with nonempty unary or binary parent lists and fresh distinct tips. Foundations' distinguishing continuation becomes a finite parent list, Possibility's classification recognizes one class inside a deletion domain and Computation's previous reuse tests can use the same distinction before sharing a result. No size or cost estimate for a physical cache.

[Peter Lammich, Refinement to Imperative/HOL](https://www21.in.tum.de/~lammich/pub/itp15_sepref.pdf#page=1) gives prior graph algorithm refinement from abstract to executable structures. This work uses functional Lean lists and a direct two-way walk criterion specialized to graph unions, building on the earlier SuiteMask, WalkBundle and Ballot proofs. No claim of general novelty, automated code generation for Rust or imperative verification.

Fresh Sol independently found both collision conditions for disjoint domains. We also allow overlap. Another Sol reviewed the nine modules, confirming visibility limits, packet and replay assumptions, and that count bounds on rows give no runtime or storage theorem. Both assignments recorded at M323 with cost unknown. Snapshot identity, rank extraction, realizable commands and the Rust implementation are external. The tests exercise particular projections. No claims about real IDs being retained across edits.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3656 from fa476896d666f9e88ab7bc8c4e3ff59350eba5aab2de0b32c260d66a7d445d44 to 579968681a60bb1ba89f14621ed87868770a42775fe42d96a760bb28a3ad3c94. Sync and all 1954 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The EmitCheck closure rebuilt 167 modules with 741 named theorems under warnings as errors. Axiom counts overlap, with propext 684, Classical.choice 637, Quot.sound 660 and 57 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-freshwalk/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.EmitGraph.diagnostic
    python3.13 -B research/lean/emit_controls.py emit_walk_control
    CHECK_CHANGED_FILES="$(vepo ls 579968681a60bb1ba89f14621ed87868770a42775fe42d96a760bb28a3ad3c94 research/lean)" vepo check

    python3.13 -B research/lean/emit_controls.py

Next compile threshold data to finite parent rows.
