# Keeping the remaining inputs

OldPadMembers and OldPadOrder show that after simultaneous removal the chain tip takes the first survivor's place up to permutation. Matching the ordered lists across histories follows independently from reach. All 1920 replacements and a simultaneous removal control passed.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Target with zero parents

HISTORYOLDPAD.md. The proof assumes bounded unit rows, arbitrary policies, k exposed sites and a positive or unrestricted source parent limit at fixed fresh count d. No transitivity of old reach is required. Only original mixed words of width at most k need a supply witness. The reach trigger still applies when k is at least two and the only mixed targets are wider. An unrestricted parent list still satisfies all other schedule and naming conditions.

Sol challenged removal of an input that acts as a blocker. All original inputs participate in the removal test and the inserted chain enters its anchor. Sol separately audited the iff and its quantifiers. Costs unknown. During drafting I corrected a name collision in a rank control. All reported controls use the corrected program. No correspondence of synthetic rows to Vepo execution is assumed.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3776 from 963a7707ae4c1bdd8a867c7ea87bf12fa393d1d968a3bbdc240940ad283d46ff to ac88b5e58616be0201f0a48067c2955a195abefe7fcda46072c48b0e0a49b43f. Sync and all 3142 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyoldpad_controls.py fresh snapshot rebuilt the OldPadLaw closure, 519 modules and 2253 named theorems under warnings as errors. Axiom counts overlap, with propext 2154, Classical.choice 2005, Quot.sound 2077 and 99 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyoldpadchain/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryOldPadding.pair
    python3.13 -B research/lean/historyoldpad_controls.py historyoldpad_chain_control
    CHECK_CHANGED_FILES="$(vepo ls ac88b5e58616be0201f0a48067c2955a195abefe7fcda46072c48b0e0a49b43f research/lean)" vepo check

    python3.13 -B research/lean/historyoldpad_controls.py

Next recover the filtered winner.
