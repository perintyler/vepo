# Signed comparisons characterize positive-word histories

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Checked equivalence

A visible input x supports target j when j wins some visible word of length at least two containing x. For each nonempty finite visible list s, retain j iff every x in s supports it. The witness words may differ. For any two words u,v whose letters belong to s, minimize cost(u,j) minus cost(v,j) among the retained labels. Report all attaining labels paired with the attained integer. Repeated letters count in u and v, and membership alone matters in s.

SignedFace.pure gives both directions. Equality of all such reports is equivalent to exact equality of the least winning ID and score, or absence, on all visible words of length at least two. The empty list is allowed for either part of a direction. This represents every signed integer weight on the support by its positive and negative multiplicities. No finite target bound is required. With infinitely many labels an unbounded-below direction and a support with no retained targets both have no attaining pairs. SignedFace.floorLaw separately preserves every integer lower bound. The zero direction already reports the retained set.

SignedFace.history adds the Round 2 assumption of a shared Bound on IDs, then shows that visible reach equality together with these reports exactly characterizes substitution under separated future extensions. Pure totals are recoverable through probes in the existing library. The released observer itself does not return them.

## Argument and counterexamples

SignedSupport uses addition and permutation of winning words. A retained i can win on some w starting with u then v then s. Extend w by a second copy of itself with the v part replaced by u. The new word still includes all of s and has the same eligible labels. In SignedFace.shift the new winner j in H costs at most the old winner i in G on the signed direction. Equality forces the same label, by the two opposite lexical tie inequalities. Reversing the histories pins every minimizer, including all ties. Conversely for the original visible word take that word itself as both support and positive part, with no negative part. Every actual winner is retained. The least label on the minimum face recovers the answer, including the absence case.

SignedFace.unrestricted refutes using all jointly reachable columns. Add a never-winning hidden target of cost one beside the sole zero-cost target. Scalar and lexical pure comparisons are unchanged, but the negative direction now selects the extra target. SignedFace.zero and labels refute comparing only minimum values. A single zero-cost column renamed to a different label yields the same numeric values throughout yet already disagrees on a doubled input.

Compare the [local Newton polytope construction, Definition 3.1.4](https://www.math.toronto.edu/~askold/2021%20UMN%201%20English.pdf), using convex hulls of active terms. Our theorem is phrased in integer directions, with partial availability, label-sensitive ties and no finite-dimensional polytope theorem assumed. Sol independently proposed a large-multiple separation argument. A second Sol confirmed report membership, the nonattainment caveat, and the common bound in the history corollary. Costs unknown.

## Controls

signed_control.py extracts the active labels with the checked classifier then evaluates the signed objectives independently. Through weights −5 to 5 on singleton, pair and repeated support lists, the two moving profiles agree for 264 directions, 24 with ties. The disposable chain has one retained common label. Removing the dominated older base preserves the minimum −1 on the direction subtracting each input once. Taking all common reachable columns changes that minimum from −3 to −1. Only database parents and lexical order are native. The removal is a table variant.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3296 from db526dfa4cc114922f6a81044d1e491d3461126b15f23c50f4f3861f8cbc2ec7 to 24fd345a514735091656f48e28f0e546cefbfc470192452838e064e966bb4fb7. Sync and all 534 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 445 modules, 2,280 theorems. Dependencies overlap, propext 2,148, Classical.choice 1,950, Quot.sound 2,036, 130 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-signed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/signed_control.py
    CHECK_CHANGED_FILES="$(vepo ls 24fd345a514735091656f48e28f0e546cefbfc470192452838e064e966bb4fb7 research/lean)" vepo check

Next compile the signed oracle from a reusable cache and bound the number of comparisons.
