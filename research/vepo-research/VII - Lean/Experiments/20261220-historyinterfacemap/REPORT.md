# Why raw images can miss a test

IfaceFlat and IfaceLift establish sufficiency. Maps onto a single old ID give a common zero-score winner. For distinct visible IDs a mixed image can hit both and restore the reachability condition. At k=2, raw assignments of four distinct labels give splits 1 to 3 and 1 to 1. A source with counts 3 and 1 covers both while missing 1 to 2 from the three-position reduction. The Sol example of counts 2,2,3 has only raw splits 2 to 5 and 3 to 4 and misses the same reduced requirement when tested with those two source patterns.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

Two fresh Sol reviews at M498, costs unknown. The challenge independently derived coverage of all face images with merged symbols. It supplied the 2,2,3 example with two narrow source patterns. The type reviewer confirmed the cap quantifier, unit rows, identity reachability in the restricted cut comparison, minimum over missed image support and the all-policy universal Boolean tree model. Both raw-only shortcuts in the controls are bounded executable checks applying the formal criterion.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3721 from 3732355dc314736bbc483988819411333602dc2d26948049cba4d9ab25e2df57 to 0a2587ac482fe0c6c7113406c3dfe0e7e22265ec0f5008a8703f3c8fb958d997. Sync and all 2587 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyinterface_controls.py fresh snapshot rebuilt the IfaceLaw closure, 287 modules and 1410 named theorems under warnings as errors. Axiom counts overlap, with propext 1333, Classical.choice 1237, Quot.sound 1281 and 77 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyinterfacemap/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryInterface.law
    python3.13 -B research/lean/historyinterface_controls.py historyinterface_map_control
    CHECK_CHANGED_FILES="$(vepo ls 0a2587ac482fe0c6c7113406c3dfe0e7e22265ec0f5008a8703f3c8fb958d997 research/lean)" vepo check

    python3.13 -B research/lean/historyinterface_controls.py

Next restrict to single hidden-edge deletions.
