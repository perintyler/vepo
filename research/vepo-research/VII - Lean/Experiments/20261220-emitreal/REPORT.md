# Compare full graph traces

Acquire a disposable graph of five ranked IDs. Treat two sibling children as visible and use the three other ranks plus 5 as model possibilities. The actual sibling pair has their common base as winner at cost two. Test four masks, including erasure of the first two and of attempts two and three. Execute the generated program with answers from the full acquired edge set and separately from its modeled fork. Compare entire printed traces. Independently rescore each packet and compute surviving candidates in Python.

The full graph remains unmodified. Packets are added to an in-memory edge list on each observation. The acquired rows, exact model, commands, masks, packet edges and outputs appear in controls.log. Different disposable IDs can change depth and trace length. This checks one correspondence and the executable observer, without establishing a native erased-trial interface.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Model, provenance and review

Use the Round 2 Algebra winner on the walk graph, unit parent edges, zero self cost, repeated inputs, least total then least ID. For each listed world i below B every visible ID points to the terminal i. The edgeless world is represented by i=B. Visible IDs are below B, with at least two distinct, and every label lies outside them. Foundations' observation is a stable fresh two-tip question asking whether one old ID wins, with absence returning false. Possibility's class key is the decoded label. The Computation measure here is global trial count under up to e announced erasures. Physical execution costs are unmeasured.

[Angluin §2.1](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) covers singleton identification. [Kirkpatrick and Klawe](https://epubs.siam.org/doi/10.1137/0214039) study ordered minimax trees. [Near-Optimal Routing Lookups, Lemma 1](https://web.stanford.edu/~balaji/papers/00nearoptimal.pdf#page=3) states the ordered feasibility test used in the prior depth proof. Here we implement depth-guided query selection, compile the question into actual parent rows and verify the resulting adaptive protocol. This is a synthesis. No claim about native allocation, universal graph identification or execution speed. See DEPTH.md and FORKPLAN.md.

Sol independently proposed filtering on a depth-reducing question and rebuilding the packet after loss, highlighting absent-target semantics and ID reuse. A separate fresh Sol confirmed the ten module types. Safety holds on all branches, correctness and cost on branches respecting the answer and erasure contract. The current observer adds each packet to the original graph independently. Accumulating edges require a separate argument. Both reviews charged at M353, costs unknown.

The clean run used visible ranks 0 and 2 with common parent 1 and candidates 1, 3, 4 and 5. The four masks produced seven packets in total, with worst-case budget five per trace.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3668 from 05b8737a8d4c2c802dc4fe001f826c85a2358981bb49b6d95e848ce4822d7e56 to 057549ab4bdcd74dc04498eaea5055c99bf32b2752bbd4106dd363d59c635505. Sync and all 2072 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkplan_controls.py fresh snapshot rebuilt the PlanLaunch closure, 438 modules and 2006 named theorems under warnings as errors. Axiom counts overlap, with propext 1904, Classical.choice 1749, Quot.sound 1826 and 102 axiom free. All five controls passed in this same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-emitreal/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkPlan.contract
    python3.13 -B research/lean/forkplan_controls.py forkplan_native_control
    CHECK_CHANGED_FILES="$(vepo ls 057549ab4bdcd74dc04498eaea5055c99bf32b2752bbd4106dd363d59c635505 research/lean)" vepo check

    python3.13 -B research/lean/forkplan_controls.py

Next check whether previous writes can accumulate without altering subsequent answers.
