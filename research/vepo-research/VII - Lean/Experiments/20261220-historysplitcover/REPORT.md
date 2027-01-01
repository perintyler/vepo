# Completeness

SplitDemand, SplitForm, SplitReduce and SplitBasis. Every required two-label image is a permutation of two blocks. Reduce the counts by their common divisor. For balance use the two-position face of any retained mixed pattern. Conversely each retained pattern arises up to permutation by assigning selected first occurrences to two labels. Through nine positions the list covered all target images, and dropping any one item failed.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Testability under a cap

HISTORYBINARY.md. The existential decision tree is deterministic, with the same finite tree and universally evaluated query library for every unknown policy Q. The unrestricted question concerns implication across all bounded pairs. Capped testing concerns Within k Q P. This differs from evaluating a fixed pair via the released finite procedure.

## Pricing the two-ID decision

HISTORYSPLIT.md. Fix a singleton target List.range d and arbitrary unknown Q. The cap limits the number of exposed old IDs in the implication. It does not limit the number of queries. Decision is Within 2 for this target and Limit counts replies along policy-induced paths. The cost is optimal among printed checkPair trees and even arbitrary per-pattern predicates universally answered over Q. One unrestricted test suffices for the different implication to the original target for d≥2.

Two fresh Sol reviews at M513, costs unknown. The challenger independently derived the coprime pair count and explained why the balanced query becomes redundant above two. The type review confirmed the two different decision domains, the arbitrary Boolean universal library, exact price, lower bound d−2 and no charge for computing an answer. The proof counts the explicit finite list directly. No asymptotic estimate or native implementation claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3725 from 65511c29539521599f236e30d53cbbdeaecdac6f6a8112b3d705df43cbd34e9f to 2dba6329f31264fb8b0b6b226f2cf0746dd7f33f8dc5ed918269722df50b6bc1. Sync and all 2627 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historysplit_controls.py fresh snapshot rebuilt the SplitLaw closure, 301 modules and 1470 named theorems under warnings as errors. Axiom counts overlap, with propext 1393, Classical.choice 1296, Quot.sound 1340 and 77 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historysplitcover/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistorySplit.law
    python3.13 -B research/lean/historysplit_controls.py historysplit_cover_control
    CHECK_CHANGED_FILES="$(vepo ls 2dba6329f31264fb8b0b6b226f2cf0746dd7f33f8dc5ed918269722df50b6bc1 research/lean)" vepo check

    python3.13 -B research/lean/historysplit_controls.py

Next derive exact query costs.
