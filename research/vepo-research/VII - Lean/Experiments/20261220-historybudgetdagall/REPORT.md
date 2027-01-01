# Existence across domains

BudgetGraphWidth and BudgetGraphExist. Some finite budget works iff a width-bounded source restriction suffices at target allowance at most one, or only trivial tests remain at higher allowance. For listed sources the maximum width works whenever any budget works. A single bound then works at all old caps if each cap succeeds. The control compared 2205 threshold decisions.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Finite fresh budgets on finite graphs

See HISTORYBUDGETDAG.md. Limited caps fresh vertices only on the source. The old cap bounds the common interface. Source and target parent allowances are independent. The graph law quantifies over all boxed DAG pairs and the deletion law over pairs differing by one hidden edge removal. The bound on all labels varies with each comparison. The universal claims in Lean are distinct from the finite Python controls and disposable Vepo graph acquisition. No Rust semantics claim.

Sol reviewed the statements and challenged the inference from ordinary transfer to finite budget. The forward reduction truncates the source to width d + k at a successful deletion budget d. On returning to rows, testing all sources with the larger budget implies agreement on that truncated subset even if more patterns now fit. Thus existence agrees. The proof does not equate the two minima for general allowances. The independent type review confirmed the fixed equivalence at source zero or target at least two, the additive bound and the distinct orders of quantification. Costs unknown.

Guarded op 3766 from 79ec2da41845073cbff626741774aeb5182fd88a3f25a6defd62f6eba7e5f578 to d1b9470db20589ad77c11e68f90c1ad96a55a0397ed8c340b5d333c5b2c87937 compiled the proof closure. The first Python control called an optional edge printer outside that closure. See first-attempt.log in the data experiment. Op 3767 changed only the control to instantiate the small graph directly. All claims here use the corrected clean replay.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3767 from d1b9470db20589ad77c11e68f90c1ad96a55a0397ed8c340b5d333c5b2c87937 to 49b47eee9a9fdd8a105a5f8a347e4727396b8609dc9c4e082160cc129780eba2. Sync and all 3036 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historybudgetdag_controls.py fresh snapshot rebuilt the BudgetGraphLeast closure, 462 modules and 2054 named theorems under warnings as errors. Axiom counts overlap, with propext 1959, Classical.choice 1824, Quot.sound 1888 and 95 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historybudgetdagall/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryBudgetGraph.allCaps
    python3.13 -B research/lean/historybudgetdag_controls.py historybudgetdag_all_control
    CHECK_CHANGED_FILES="$(vepo ls 49b47eee9a9fdd8a105a5f8a347e4727396b8609dc9c4e082160cc129780eba2 research/lean)" vepo check

    python3.13 -B research/lean/historybudgetdag_controls.py

Next separate the two different thresholds.
