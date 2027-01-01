# Infinite policies with opposite answers

FiniteLaw and FinitePair. Testability, a finite positive certificate, any finite implying list, a finite basis drawn from P and uniformly bounded positive representatives are equivalent. Without this bound every finite predicate sequence admits a matching but inadequate finite subpolicy. The skew family has a label occurring once. A positive proportional representative must be at least as long as the original. The balanced repetitions from two copies onward have a representative of length two. Twelve terms of each family illustrate the result.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Infinite target

HISTORYFINITE.md summarizes the reduction. For mixed words require a uniformly bounded positive representative with the same label proportions. The representative need not be in the target. Empty representatives are invalid since both sides of the cross multiplication would be zero. The result quantifies over arbitrary unknown policies, arbitrary predicate libraries for necessity and printed comparisons for sufficiency. The certificate observes the positive policy P itself. This is a question about implication across all bounded graphs. The finite procedure for a particular pair of histories in Round 2 does not fix a uniform graph bound.

Two independent Sol reviews at M488, costs unknown. First challenge derived bounded primitive length via the greatest common divisor of positive counts and used the policy containing all words for necessity. Sampling P itself strengthens this to witnesses inside P. The audited Lean statement uses proportional representatives directly. Separate type review confirmed the equivalences for arbitrary unknown policies, the fixed certificate cost and the classical choices. No uniqueness of bases asserted. The finite table can grow exponentially. No complexity claim for selecting patterns or answering a query.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3718 from 2d6d209c9386302524b22bc7a640f18bb9322ac2ee0636b161da83ad2c99d483 to e45054897a9207e0a39b5ab16a548a7d2a9ab9a130b1460c95d35fd371c77e16. Sync and all 2559 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyfinite_controls.py fresh snapshot rebuilt the FinitePair closure, 273 modules and 1346 named theorems under warnings as errors. Axiom counts overlap, with propext 1272, Classical.choice 1178, Quot.sound 1221 and 74 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyfinitelaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryFinite.contrast
    python3.13 -B research/lean/historyfinite_controls.py historyfinite_law_control
    CHECK_CHANGED_FILES="$(vepo ls e45054897a9207e0a39b5ab16a548a7d2a9ab9a130b1460c95d35fd371c77e16 research/lean)" vepo check

    python3.13 -B research/lean/historyfinite_controls.py

Next compare scaled and skew families on acquired ranks.
