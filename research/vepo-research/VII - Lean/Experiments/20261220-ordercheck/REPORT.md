# Compute the exact number of adaptive trials

OrderTags.tagLaw shows that equality of the greatest visible threshold reached by a label is equality of all visible comparisons. Encode no threshold by 0 and a threshold t by t+1. The grid removes duplicate visible IDs and sorts bin labels. OrderGroups.leafLaw connects flat residual cost to occupancy. OrderSplit and OrderDivide show that every cut splits at a boundary and every boundary can be used, preserving counts on both sides.

OrderDepth.same equates depth ≤ k with the prior exhaustive can procedure. The endpoint uses at most 2^max(0,N−1) positions. trials adds the global erasure allowance exactly for positive depth. optimal is equivalent to one rising fresh strategy returning the right label under all policies from every requested offset. forced shows any policy-specific strategy needs this much, even without a rising schedule or two visible vertices. The arithmetic computes the minimum. It does not synthesize a request tree.

Compared 105 layouts in reversed candidate order to independent game search, including empty and singleton lists, repeated visible IDs and a heavy middle group. Repeated candidates break the interpretation. At visible 1 and 3, labels [0,0] give one trial while [0] gives zero. The guide examples were executed.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Basis, assumptions and review

Round 2 Algebra supplies the parent-walk model. The ranked specialization has all visible vertices pointing to one hidden terminal, or no edges at baseline. Each candidate i is outside the visible set and at most B, with B denoting baseline. Visible ranks lie below B. The graph upper bound requires two distinct visible IDs. Assume no duplicate world labels. Foundations' observation is one stable old-target question. Possibility's key is the output world label. Computation's resource here counts attempts, including marked erasures. Timing, storage and arbitrary parent graphs are outside this result.

[Kirkpatrick and Klawe, Alphabetic Minimax Trees](https://epubs.siam.org/doi/10.1137/0214039) study the ordered tree objective. [Near-Optimal Routing Lookups, Lemma 1](https://web.stanford.edu/~balaji/papers/00nearoptimal.pdf#page=3) states Yeung's characteristic inequality with this ordered round-up recurrence. We use its integer specialization. The contribution is the graph reduction through permitted questions, singleton postponement, grouping and exact strategy-budget equivalence. See DEPTH.md. This is a synthesis with classical results.

Sol independently derived the interval formula and suggested moving singleton queries below cuts. Its claim that no individual path gets longer is false. A world accepted on the first singleton can need two trials after reordering. Our proof controls worst-case depth by reinsertion. A separate fresh Sol confirmed the twelve modules' scope including the stronger lower bound, empty groups, and computed budget versus existential strategy. Both charged at M348, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3665 from 2802f8f0f217edee1b1c0f034d9d25a33975f46268cc5e2cd85e2cef4aac14ff to 05b8737a8d4c2c802dc4fe001f826c85a2358981bb49b6d95e848ce4822d7e56. Sync and all 2055 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The minimax_controls.py fresh snapshot rebuilt the OrderDepth closure, 428 modules and 1979 named theorems under warnings as errors. Axiom counts overlap, with propext 1877, Classical.choice 1725, Quot.sound 1802 and 102 axiom free. All five controls passed in this same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-ordercheck/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.OrderedDepth.optimal
    python3.13 -B research/lean/minimax_controls.py minimax_test_control
    CHECK_CHANGED_FILES="$(vepo ls 05b8737a8d4c2c802dc4fe001f826c85a2358981bb49b6d95e848ce4822d7e56 research/lean)" vepo check

    python3.13 -B research/lean/minimax_controls.py

Next verify the depth calculation against data using actual ID order.
