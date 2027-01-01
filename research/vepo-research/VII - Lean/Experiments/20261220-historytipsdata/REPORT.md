# Controlled comparison on acquired ranks

The first attempt compared raw solver assignments. This failed for [1,1,0] versus [0,0,1], with different numeric winners on the corresponding old graphs. They agree up to renaming. We retained that check and rebuilt the long continuation also at the exact short assignment and verified identical old graphs, original and selected words before comparing. On both examples, the maximal score and winner agreed between constructions on each graph. The old deletion switched winners in both constructions. Appends fell from 13 to 4 and 12 to 3. Native observations apply to the disposable graph. The generated deletion pairs and schedules are modeled.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Short replay

HISTORYTIPS.md and HISTORYREPLAY.md. We keep the same old graph construction with one hidden edge deleted. A winner changes on the selected mixed projected word. Each selected tip enters the old history at its assigned ID in one step. The first selected tip also reaches any discarded classes, all fresh roots. Fresh roots give no additional old paths. The construction can have unbounded fan-in. A proper face is an ordered filter of distinct sites. A raw query can repeat each site.

A fresh Sol critic identified the repeated single-tip and score-only limitations, plus the difference between distinct selected tips and distinct entries. A second Sol audit checked the precise short replay type, old graph hypotheses and optimality scope. Agent costs unknown. We have no proof of minimal total appends for arbitrary namings that can reuse old IDs. A next test puts the discarded tips on a chain to require only one parent per append.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3740 from 4cd5c2006a45e5733e24347b8ffd8769dafd0a66748b487b276013e4d73a5559 to e630d64915aed17675de7c721a6388e5849637f61aeb659aab9581625928b70a. Sync and all 2761 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historytips_controls.py fresh snapshot rebuilt the TipsLaw closure, 354 modules and 1648 named theorems under warnings as errors. Axiom counts overlap, with propext 1566, Classical.choice 1457, Quot.sound 1510 and 82 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historytipsdata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryTips.law
    python3.13 -B research/lean/historytips_controls.py historytips_native_control
    CHECK_CHANGED_FILES="$(vepo ls e630d64915aed17675de7c721a6388e5849637f61aeb659aab9581625928b70a research/lean)" vepo check

    python3.13 -B research/lean/historytips_controls.py

Next test whether a single parent per new vertex always suffices for this implication counterexample.
