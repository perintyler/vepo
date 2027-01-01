# Native realization of a printed request

Create an isolated base and two independent children through Vepo. Sort these old IDs, ask the Lean compiler to distinguish the fork from one missing link and instantiate its 50 fresh rows using guarded child edits and conflict-free composition. In one read transaction compare all 55 actual parent links, including the two old ones, against the predicted pairs. Rescore eight distinct tips by graph traversal on native IDs. The first run gave a unique old winner at 32, followed by a fresh candidate at 33. In the projection deleting one old edge the fresh candidate won at 33. Both minima were unique, so numeric fresh ranks versus actual lexical order could not determine either winner.

Only the upper graph was instantiated. The projection was calculated in memory. The Lean verifier accepted both correctly generated augmented books with opposite verdicts and rejected four corruptions. The stored rows and arithmetic were checked on this fixture. No direct observation of an internal Rust score or proof of native behavior is claimed.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Contract, scope and review

Algebra's fixed interface is visible ids, with old walks from visible sources (expose). Extension.fresh and parents provide the new steps, and Path permits an extension prefix followed by an old walk. Edge pairs list child then parent. Scored observations count every occurrence and use the smallest natural ID for tied totals. The generalized correspondence result allows cycles. The compiled requests use legal separated extensions with nonempty unary or binary parent lists and fresh distinct tips. Foundations' distinguishing continuation becomes a finite parent list, Possibility's classification recognizes one class inside a deletion domain and Computation's previous reuse tests can use the same distinction before sharing a result. No size or cost estimate for a physical cache.

[Peter Lammich, Refinement to Imperative/HOL](https://www21.in.tum.de/~lammich/pub/itp15_sepref.pdf#page=1) gives prior graph algorithm refinement from abstract to executable structures. This work uses functional Lean lists and a direct two-way walk criterion specialized to graph unions, building on the earlier SuiteMask, WalkBundle and Ballot proofs. No claim of general novelty, automated code generation for Rust or imperative verification.

Fresh Sol independently found both collision conditions for disjoint domains. We also allow overlap. Another Sol reviewed the nine modules, confirming visibility limits, packet and replay assumptions, and that count bounds on rows give no runtime or storage theorem. Both assignments recorded at M323 with cost unknown. Snapshot identity, rank extraction, realizable commands and the Rust implementation are external. The tests exercise particular projections. No claims about real IDs being retained across edits.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3656 from fa476896d666f9e88ab7bc8c4e3ff59350eba5aab2de0b32c260d66a7d445d44 to 579968681a60bb1ba89f14621ed87868770a42775fe42d96a760bb28a3ad3c94. Sync and all 1954 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The EmitCheck closure rebuilt 167 modules with 741 named theorems under warnings as errors. Axiom counts overlap, with propext 684, Classical.choice 637, Quot.sound 660 and 57 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-freshnative/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.EmitGraph.diagnostic
    python3.13 -B research/lean/emit_controls.py emit_native_control
    CHECK_CHANGED_FILES="$(vepo ls 579968681a60bb1ba89f14621ed87868770a42775fe42d96a760bb28a3ad3c94 research/lean)" vepo check

    python3.13 -B research/lean/emit_controls.py

Next remove the need for external shortest-distance books with a certified graph traversal.
