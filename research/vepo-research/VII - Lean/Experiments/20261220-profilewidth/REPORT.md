# Exact rational width from local row witnesses

20 December 2026 UTC. Release checked on 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 distinguishes deterministic row keys, shared rational linear coordinates and identifying probes on a common continuation domain. The tests here are Boolean columns represented by their supports on a common state type X. The top-level questions are independent of how a verdict is obtained. Do not fold acquisition failure into a successful bit. [Ganter, §5](https://ceur-ws.org/Vol-959/paper21.pdf) recalls the unique meet-irreducible generators of a closure system. [Rota, §3](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/rota1.pdf) gives zeta invertibility for partially ordered sets. Here we test exactly when those structural methods price actual observation tasks. No native or timing claim. Costs unknown.

## Machine checked

Shared.Profiles.Linear.Span allows arbitrary rational-valued feature functions on X, fixed rational coefficients and finite addition. Decodes requires every indicator function to be reconstructed pointwise. No finite-state or encoding-size assumption.

Sharp proves the least number of homogeneous features is the number of distinct nonzero columns when each nonempty subfamily of their representatives has a state making exactly one true. The indicators themselves suffice. To prove necessity, at an isolating state x some feature g is nonzero. Replace every feature f by the function sending y to f(y)−f(x)g(y)/g(x). This eliminates g while preserving all remaining targets because they vanish at x. Induct. No matrix library is needed.

Width specializes to principal profiles. Each live support has a least positive row. Pick an inclusion-maximal support in any remaining subfamily. Its least positive row isolates it. This recovers the incidence-matrix method by direct elimination. For affine decoders a constant-one function is free. On nonempty domains affineWidth counts exactly the distinct nonconstant supports if the augmented tests including truth are principal. MeetAffine applies this to every meet-closed profile set.

## Boundaries

Sol challenged the affine transfer with complementary indicators. They require two homogeneous features but admit one affine feature. Their sum is the constant one, so adding truth gives three distinct live tests decoded using only two features, refuting unconditional homogeneous counting. The second audit distinguished explicit existence of the affine witness from a minimality claim on this example. A draft reduction of rational literals was replaced by rational identities. profile_control.py used exact fraction elimination on all 278 domains from meetprofiles. Ten have independent live columns even though some subfamily lacks an isolating state. The condition is sufficient. No storage or adaptive access bound follows.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3473 from 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905 to 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666. Sync and all 1041 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 893 modules, 3,912 theorems. Dependencies overlap, propext 3700, Classical.choice 3373, Quot.sound 3520, axiom-free 208.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-profilewidth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/profile_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666 research/lean)" vepo check

Next separate independent product prices.
