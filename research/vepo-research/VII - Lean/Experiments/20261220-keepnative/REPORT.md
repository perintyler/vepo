# Model cumulative trials over acquired rows

Resolve five full disposable Delta IDs and read the parent relation in one read-only transaction. Verify the five expected edges. For two sibling ports the parent is the class label. On the acquired graph and separately on its synthetic loop variant run four masks and five stores each. Recheck the label, all observed bits, the trace agreement and exact accumulated edges. Adding an edge between visible siblings causes rejection. Adding a synthetic edge from the first tip to the second at the first block changes the minimum to cost one.

Only ID resolution and the input graph are native. All packet writes, loops, collisions, and erasures are hypothetical. The pair order can vary across replays. See controls.log for acquired rows, generated calls and full sample traces.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Model, sources and review

Algebra's parent graph uses unit walks, zero self, repeated inputs and least total then least ID. Foundations' observations here are stable two-tip questions with a named old target. The absence of a winning target gives false, a marked loss gives none. The Possibility key is the class represented by a common hidden parent i below B or by B for an edgeless model. Computation counts all logged attempts under a global loss allowance. The visible IDs lie below B with two distinct entries. Listed labels are distinct and invisible. This is a restricted population of arbitrary graphs with those visible histories.

[Ramalingam and Reps](https://www.sciencedirect.com/science/article/pii/S0196677496900462) handle incremental shortest paths including mixed graph updates. [Angluin §2.1](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) treats identification by queries. Here the contribution is a synthesis. We certify when insertion preserves even nonminimal visible walk lengths and when a changing graph permits the same strategy and worst-case trial count as a static representative. See KEEPTRIAL.md and FORKPLAN.md for interfaces. No runtime or native mutation guarantee.

A fresh Sol challenge raised dangling references, activation of existing parent edges and direct access to stored rows. Its proposed target restrictions are stronger than necessary. The proof permits arbitrary destinations within the append model. A separate fresh Sol confirmed the six modules' statement boundaries, including the fixed store and safe tree restrictions. Both recorded at M358, cost unknown. Only the all-writes policy here explicitly requires retaining every packet edge. Each append follows the recorded reply or marked erasure. No concurrent change to the current observation is modeled.

Clean run with ports 3 and 2, base 1 and labels 0,1,4,5. All 130 attempts across 40 traces passed. One synthetic tip collision changed (cost, ID) from (5,1) to (1,12).

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3669 from 057549ab4bdcd74dc04498eaea5055c99bf32b2752bbd4106dd363d59c635505 to 26a34d02faf846bb32bd4ed15b987e08d9933a4cab9ff49598c6c4e4ac965f67. Sync and all 2085 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The keeptrial_controls.py fresh snapshot rebuilt the KeepCheck closure, 444 modules and 2028 named theorems under warnings as errors. Axiom counts overlap, with propext 1926, Classical.choice 1768, Quot.sound 1847 and 102 axiom free. All five controls passed in the same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-keepnative/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.KeepTrial.exactClass
    python3.13 -B research/lean/keeptrial_controls.py keeptrial_native_control
    CHECK_CHANGED_FILES="$(vepo ls 26a34d02faf846bb32bd4ed15b987e08d9933a4cab9ff49598c6c4e4ac965f67 research/lean)" vepo check

    python3.13 -B research/lean/keeptrial_controls.py

Next replace the general equivalence check for these classes with a structural test.
