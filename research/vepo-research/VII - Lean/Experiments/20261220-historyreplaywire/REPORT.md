# Shared extension

ReplayWire and ReplayArm. Choose the competitor cutoff to be the old winning score and a common bound above both old histories. Preserve original equality via named tips. Compare raw if selection equals the original and maximal otherwise. One raw example changes winner 3 to 4 at score 15, with maximal result unchanged. A four-distinct example preserves absent raw answers but changes maximal winner 3 to 4.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Explicit continuation

HISTORYREPLAY.md and HISTORYSOLVER.md. Origin retains original and selected words with a total assignment valid on the selection. The record prints an exposed set and two edge lists, a shared parent table, two input patterns and their tip names, a raw comparison flag and a distinguishing ID. The proof model uses HistoryShape.wire. There is one fresh tip per symbol. Omitted symbols are fresh roots, so attaching them cannot introduce old routes. For the selected symbols a second parent provides a common fresh competitor. The center wins the old comparison in the first graph and is unavailable in the second.

A fresh Sol challenge warned against attaching omitted old tips, which could introduce unintended routes. A separate Sol review checked the source and target quantifiers, choice of observation arm and exact parent table membership. The proof here does not claim the serialized order is topological or free of duplicates. The controls check those properties for their examples, with a general schedule theorem next. Costs unknown. The emitted tuple contains neither a proof object nor a total assignment.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3737 from c365ade82b283d748206b57403e3294500442f7a50f03cab38abefcff47104d1 to a065b0b874bb7cd1bf4b997cb3f316d567e0b681dec9c8231fce8fc059aa68de. Sync and all 2734 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyreplay_controls.py fresh snapshot rebuilt the ReplayLaw closure, 341 modules and 1608 named theorems under warnings as errors. Axiom counts overlap, with propext 1526, Classical.choice 1420, Quot.sound 1472 and 82 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyreplaywire/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryReplay.law
    python3.13 -B research/lean/historyreplay_controls.py historyreplay_wire_control
    CHECK_CHANGED_FILES="$(vepo ls a065b0b874bb7cd1bf4b997cb3f316d567e0b681dec9c8231fce8fc059aa68de research/lean)" vepo check

    python3.13 -B research/lean/historyreplay_controls.py

Next package the concrete continuation record.
