# When a fixed batch must contain every intersection generator

20 December 2026 UTC. Release checked on 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 distinguishes deterministic row keys, shared rational linear coordinates and identifying probes on a common continuation domain. The tests here are Boolean columns represented by their supports on a common state type X. The top-level questions are independent of how a verdict is obtained. Do not fold acquisition failure into a successful bit. [Ganter, §5](https://ceur-ws.org/Vol-959/paper21.pdf) recalls the unique meet-irreducible generators of a closure system. [Rota, §3](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/rota1.pdf) gives zeta invertibility for partially ordered sets. Here we test exactly when those structural methods price actual observation tasks. No native or timing claim. Costs unknown.

## Machine checked

Shared.Profiles takes a finite list of tests, possibly on infinitely many states. Two labels with the same support are interchangeable. Identifies requires the chosen supports to recover the full response profile, allowing states with identical complete profiles to remain indistinguishable.

A support is forced iff there is a pair of states differing on it alone. Otherwise deleting it leaves an identifying batch. LeastLaw proves that a least identifying family exists iff all forced supports together identify. In that case they are the least family.

The core consists of live supports maximal among those missing some state. Among subsets of the given tests, byCore proves that containing the core is equivalent to generating every nonempty support by intersection of selected supersets, using the universal set for an empty intersection. For a state outside a live support, climb to a maximal larger support that still excludes it. Every such generating family identifies. ExactCondition proves that the converse holds for every selection iff each core mask has a private pair.

FixedBatch proves this criterion under binary intersection closure of observed rows. Find a least positive row for a core mask by intersecting finitely many witnesses. Intersect that row with the negative state witnessing maximality. The resulting row and the least positive row differ only on the core mask. Sol had the same local idea. Its initial explanation compared the negative state with the meet, reversing the needed containment. The proof compares the least positive row with the meet. A separate audit confirmed the scope.

## Failures and controls

Opposite tests on one bit have least positive rows but either test alone identifies, so no least batch. For two bits plus their OR the two bit tests form a least batch even though they cannot generate OR by intersections. profile_control.py checked all 278 domains with zero through three labeled tests and 1,946 selections after collapsing aliases. There were 142 closed domains and 80 further domains with every core support forced. In 21 cases a least batch existed and was strictly smaller than the core. This distinguishes identifying response profiles from generating supports.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3473 from 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905 to 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666. Sync and all 1041 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 893 modules, 3,912 theorems. Dependencies overlap, propext 3700, Classical.choice 3373, Quot.sound 3520, axiom-free 208.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-meetprofiles/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/profile_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666 research/lean)" vepo check

Next bound homogeneous and affine decoder widths.
