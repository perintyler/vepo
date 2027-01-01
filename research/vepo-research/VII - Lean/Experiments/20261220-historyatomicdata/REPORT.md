# Three modeled histories on four acquired ranks

Acquire five old IDs and parent edges. A modeled deletion from a to base is detectable by all three patterns on b and c. Separately build a disjoint union of the two generated examples on four ranks. Put the remaining hidden IDs in disjoint sorted blocks and test the original and each single deletion. All three pairs are distinguished jointly, and neither first nor second pattern suffices by itself. This finite union example is independently scored in Python. The formal restricted example uses two specified comparisons.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Target quantifiers

HISTORYATOMIC.md and HISTORYDAG.md explain the implication. TestsPrinted uses every deletion owner for every mixed target. The individual probe theorem permits an arbitrary single owner. A question about contextual agreement on the printed graphs is stronger than reading an old answer directly. Extension size and checking cost are not bounded here.

The first Sol challenge suggested retaining whole fibers. That would work for a different filtering convention. First-occurrence filters require the representative construction, with a counterexample in historyatomic_section_control.py. The reviewer also suggested the restricted cooperation issue. A separate Sol confirmed all-target and all-owner quantifiers, per-target source selection before the history quantifiers, ability to merge entries, and the difference between Restricted at owner zero and universal implication. Both assignments at M473, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3714 from ac6e0bd4c77dc0e09e25d6a23296ad1c626b5b111415c3e7f93a4f6e81252770 to 8675f61beb1c1b48ae6a577a22ec4eb24bf4b56eae90a6ac2402a76e10e7a6d0. Sync and all 2519 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyatomic_controls.py fresh snapshot rebuilt the AtomLaw closure, 259 modules and 1285 named theorems under warnings as errors. Axiom counts overlap, with propext 1211, Classical.choice 1122, Quot.sound 1164 and 74 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyatomicdata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryAtom.law
    python3.13 -B research/lean/historyatomic_controls.py historyatomic_native_control
    CHECK_CHANGED_FILES="$(vepo ls 8675f61beb1c1b48ae6a577a22ec4eb24bf4b56eae90a6ac2402a76e10e7a6d0 research/lean)" vepo check

    python3.13 -B research/lean/historyatomic_controls.py

Next price adaptive Boolean agreement tests for a finite target policy.
