# Sharp answer cost

KCostLaw.cost and KCostUniform.uniformDecision. A representative list attains a budget equal to its length. No smaller budget suffices even allowing arbitrary tests under the universal reply semantics. Zero tests when min(k,d)<2 and one when 2≤d≤k. Repeated equal counts and arbitrary distinct namings transfer, whereas the extra copy of one label in [4,4,8,1] breaks the reverse equivalence with [0,1,2]. Numerical control at d=7 gives 0,0,8,9,6,3,1,1,1 for caps zero through eight.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Uniform targets

See HISTORYISOM.md for proportional profiles and HISTORYKCOST.md for the new result. The canonical target permits only List.range d. KCostUniform transfers correctness of each decision tree to every word with d distinct labels of equal multiplicities. The cap is a bound on old exposed IDs. Unknown policies may be infinite. Decisions concern implication on all bounded unit pairs. Budget counts Boolean replies on each source policy. The finite graphs in the control instantiate probes using actual coordinates, with no assumption of a Vepo decision-tree interface.

A fresh Sol challenge independently predicted the full-width count and the rise and fall at d=7. A second Sol audited the types and identified the initial restriction to the canonical target. After the transfer lemma, review confirmed the same tree works unchanged for every uniform target. Costs unknown. Unequal target counts are outside that generalization. The Lean enumeration of numerical costs at arbitrary caps remains open.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3728 from 1c59ccfec7780f20db16d67517d789cb6d80ce19f78521a8150e8f40b3f3cae8 to 82549192fe9ad8415da93fa43cfe9d851d61ba177afbbbf49d6e32aca324f568. Sync and all 2654 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historykcost_controls.py fresh snapshot rebuilt the KCostUniform closure, 311 modules and 1508 named theorems under warnings as errors. Axiom counts overlap, with propext 1430, Classical.choice 1332, Quot.sound 1377 and 78 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historykcostlaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryKCost.distinctDecision
    python3.13 -B research/lean/historykcost_controls.py historykcost_law_control
    CHECK_CHANGED_FILES="$(vepo ls 82549192fe9ad8415da93fa43cfe9d851d61ba177afbbbf49d6e32aca324f568 research/lean)" vepo check

    python3.13 -B research/lean/historykcost_controls.py

Next compare the formula against acquired coordinates.
