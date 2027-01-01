# Finite paired search

Checked 24 histories per order. An old price is at most four, so lengths one through six suffice to enumerate raw answer partitions. The recursion tries all pairs of informative splits in a candidate rectangle and checks every child with nonempty intersection. Constant splits may be refined and disjoint rectangles have known answer. No four-round solution on [2,3,0,1,4] after 367994 selections. Four suffice and three fail on [3,1,4,2,0] after 55645 selections. The five upper bound is separate.

21 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Two-parent lines

HISTORYSHORTCUTS.md and HISTORYTWOPARENTS.md. Public order with all consecutive links and at most one extra forward parent per visible source. The two boxed DAGs are closed under parents and have a common ID bound. The paired chain tester sees raw IDs on fresh extensions using arbitrary positive lengths on either side, with truthful deterministic tables. Each paired round costs one. The proof gives a uniform upper bound and a separation from the unrestricted case. Exact depths in two orders come from separate finite Python enumeration, with no proof of those lower bounds in Lean.

Sol first challenged the strategy by adding both a→e and a→c. Along with mandatory a→b that violates the promise. On review Sol confirmed the conditional test under the promise. Retained the example as a negative control. Independent Sol type review confirmed the block and full scopes and that the lower bound is for unrestricted shortcuts. Costs unknown. A draft driver needed explicit Lean pair types before the checks passed. Fixture IDs and original parent edges are acquired, the line completion and comparison graphs are synthetic. No native protocol claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3793 from 6964272665e038d027c91abe73bb9977d2d2f5253540431c13c526fda33fae6d to 3b636cd5a3c9e22dd56776582c7d64ad4fc9a3013713dcde472bd3ab4aede8d5. Sync and all 3359 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historytwoparents_controls.py fresh snapshot rebuilt the TwoParentsLaw closure, 727 modules and 2955 named theorems under warnings as errors. Axiom counts overlap, with propext 2824, Classical.choice 2617, Quot.sound 2715 and 131 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historytwoparents/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryTwoParents.contrast
    python3.13 -B research/lean/historytwoparents_controls.py historytwoparents_game_control
    CHECK_CHANGED_FILES="$(vepo ls 3b636cd5a3c9e22dd56776582c7d64ad4fc9a3013713dcde472bd3ab4aede8d5 research/lean)" vepo check

    python3.13 -B research/lean/historytwoparents_controls.py

Next prove the grouped test.
