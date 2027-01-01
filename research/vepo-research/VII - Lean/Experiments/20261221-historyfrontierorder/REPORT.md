# Intermediate optima

HistoryFrontier.between. If the intermediate optimum lies between equal endpoints then it agrees with them. Absence also obeys this interpolation. Raw IDs alone can return to the initial value. Reused the graph from range_order_control.py with (price,ID) sequence (4,0), (2,1), (2,0). The probe pair rejects both alternatives.

21 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Minimal failing comparisons

HISTORYFRONTIER.md. The reference and finite comparison list use bounded rows with unit diagonal and zero distance only to self. No parent closure or full exposure needed. Word requests include an exposed head, nonempty exposed tail and honest reference optimum, or absence. Equal price and ID include lexical ties. For the concrete monotone specialization, every reference cost is available or improved at the same input and candidate ID. General law permits transitive comparisons and either direction of interpolation on each listed word.

Sol challenged the meaning of ties. A minimal failure has no strictly smaller failure, allowing mutually comparable equivalents. Sol noted that fractional costs invalidate the adjacent-cutoff argument. Sol type review confirmed the criterion for supplied lists, with no frontier construction or unconditional adequacy claim. Costs unknown. No charge for acquiring the exact reference. Observations are raw and use the fresh-root construction in Probe.lean. Real fixture parent records and IDs, synthetic extensions and comparison variants. No native protocol claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3797 from be4b6b998c657860013accbac407c3f14bfecd2f14d81b1e468a1810a242bbd5 to bf157b0c0d8494b0bd8440016f3f1704e8f85893241d869360b507c86b0d19a6. Sync and all 3421 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyfrontiertags_controls.py fresh snapshot rebuilt the FrontierReuse closure, 757 modules and 3027 named theorems under warnings as errors. Axiom counts overlap, with propext 2894, Classical.choice 2684, Quot.sound 2784 and 133 axiom free. All ten controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary. The main audit and all ten controls replay with python3.13 -B research/lean/historyfrontiertags_controls.py, including the FrontierLaw dependencies and five minimal failure controls.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261221-historyfrontierorder/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryFrontier.monotone
    python3.13 -B research/lean/historyfrontier_controls.py historyfrontier_order_control
    CHECK_CHANGED_FILES="$(vepo ls bf157b0c0d8494b0bd8440016f3f1704e8f85893241d869360b507c86b0d19a6 research/lean)" vepo check

    python3.13 -B research/lean/historyfrontier_controls.py

Next combine finite descent with history equivalence.
