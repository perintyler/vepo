# Compiling signed optimum queries from a reusable suite

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Checked interface

Pricing.Book assigns each seed a visible winning word of length at least two, its winning label and its exact score. That word must contain every input that occurs in any winning word of its owner. Every used label needs a seed. The cache is supplied, or constructed from a table by Pricing.bank and fromTable using Correct q, Valid and Listed. These are the same all-input witnesses developed for the delay probes. The hidden costs are unnecessary at decode time.

For a nonempty support s, retain seeds containing all of s. For any words u and v supported on s, ask one adjusted pure word per retained seed. Pricing.reportLaw proves that output membership coincides exactly with SignedFace.Face, including all ties, for the direction cost(u) minus cost(v). Pricing.nodup removes duplicates. If no target qualifies the result is empty. CorrectOn requires a best ID and total only on the generated requests. Feasible proves those requests are visible, admissible and have answers. The Round 2 observer returns IDs, with totals exposed by earlier continuation arguments. Each query here is charged as a scored word. Neither building a cache nor extracting scores from ID-only observations is included.

## Proof and bound

For cached word w of score a take M = length(v)+1. Use w followed by u and one copy of w with x erased for each occurrence x of v. Each erasure removes one occurrence in its own copy. This retains exactly the original support. Size proves length M·length(w)+length(u)−length(v). Amount proves the same additive formula for each common label's cost. For returned winner j of score b compute b−M·a. Bracket places this between the signed value of j and that of the seed owner. If the owner minimizes then both inequalities are tight and lexical optimality in both words forces j to equal the owner. Hence every minimizer appears and each returned label at the least normalized score minimizes. Count is the number of retained seed occurrences, with one seed per retained target for a bank built on distinct target labels. The simple all-pairs minimum filter can use quadratic comparisons.

## Controls and independent review

A fresh Sol challenger independently proposed scaling a cached word and shifting its counts. The first type reviewer confirmed the membership result but overextended ownership to all returned minimizers. In PriceReport the valid seed owners 0,1,2 yield normalized pairs (1,1),(1,1),(0,4). Both copies of (1,1) survive the raw filter, including the query of owner zero. Thus even distinct seed owners cannot justify assigning the score to the issuing owner or assuming unique raw output. Pricing.sampleBook, observations and changedOwner certify this example. A separate fresh Sol reviewer confirmed the counterexample and the deduplicated result. Costs unknown.

Compare the directional optimization oracle of [Emiris et al.](https://arxiv.org/pdf/1108.5985) for resultant polytopes. Here access is limited to nonnegative count words on a varying set of eligible labels. The cache permits signed directions with ties preserved. No novelty claim.

pricing_control.py checks 162 signed directions on the two moving profiles against independent arithmetic, including 18 ties and 486 generated requests. It checks owner changes, duplicates, an empty suite, and one retained label at signed value −1 in the disposable Vepo chain. The native evidence is parent and lexical order only. The oracle in that script is a small fixture evaluator.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3299 from 24fd345a514735091656f48e28f0e546cefbfc470192452838e064e966bb4fb7 to ec6036b180005cf893789c17f523c180a528b415f473d4bca9a1ffb08ce01258. Sync and all 547 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. Joint replay of 456 modules and 2,332 theorems. Dependencies overlap, propext 2,198, Classical.choice 1,993, Quot.sound 2,081, 132 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-pricing/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pricing_control.py
    CHECK_CHANGED_FILES="$(vepo ls ec6036b180005cf893789c17f523c180a528b415f473d4bca9a1ffb08ce01258 research/lean)" vepo check

The two controls are in the joint controls.log. Also run python3.13 -B research/lean/querybound_control.py. The independent control for each run was recorded separately in draft.log.

Next determine if the request count can be forced in the worst case. The companion querybound experiment tests that lower bound on this same revision.
