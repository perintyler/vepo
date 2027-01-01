# Exact capacity

HistoryDifferent.law gives 1 at zero, max(2^k,3^(k−1)) thereafter. The required size is C for endpoint winners and truncated 2C−1 in general. At C=5 separate lengths suffice in three attempts, while common lengths require four in general. Checked 15 budgets with separate and common threshold games.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Simultaneous lengths

HISTORYSPLITPAIR.md. Reliable replies. Choose both legal lengths before either reply in a paired attempt. The deterministic policy takes x,y,c with common order, known winner c distinct from x and common exposure and ID bound. It must decide whether prices agree. Attempts exclude winner acquisition and construction of chain replies. The endpoint flag requires c=y when set. The unrestricted case includes both possible winner classes.

Sol independently checked the interval invariant, unequal child ranges, boundary cuts, padding and the exact capacity. Sol checked the types and the interpretation of the flag. Costs unknown. The proof tracks intersection size and whether the two intervals coincide. The upper strategy clips out-of-domain physical questions, replacing replies by known constants. This is a uniform guarantee over bounded unit rows with valid replies, with the lower bound realized on full squares of independently feasible inputs. No erasures, arbitrary pre-adapted queries within an attempt, or native strategy claims.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3788 from 8e51951eea56c6d1a96d8fe6281d62545f9411db440273e14ad481d76de96325 to 74798cee350b194b5b505b0636251abdcde9aeaf2a84e12f5e9ff66cce32b2e5. Sync and all 3278 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historysplitpair_controls.py fresh snapshot rebuilt the DifferentLaw closure, 688 modules and 2861 named theorems under warnings as errors. Axiom counts overlap, with propext 2734, Classical.choice 2529, Quot.sound 2626 and 127 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historysplitpairlaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryDifferent.law
    python3.13 -B research/lean/historysplitpair_controls.py historysplitpair_law_control
    CHECK_CHANGED_FILES="$(vepo ls 74798cee350b194b5b505b0636251abdcde9aeaf2a84e12f5e9ff66cce32b2e5 research/lean)" vepo check

    python3.13 -B research/lean/historysplitpair_controls.py

Next challenge on ranked data.
