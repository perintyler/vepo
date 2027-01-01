# Exact uniform cutoff

RawCapLaw.law. Under target bounds d on width and m on length the shortcut is universally sound precisely for k below two, d at most k or m at most k+1. Otherwise take 0 followed by the range from zero through k, with a single repeated zero. Coverage fails already at cap two although every raw assignment under k passes. Compared 200 cap combinations against the explicit witness. The law is universal over policies and exceeding the bounds need not break every instance.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Raw image shortcut

HISTORYRAWCAP.md gives the threshold. Checks tests all mixed images of raw P-words within the cap using arbitrary assignments to labels. Every source match may use a filtered first-occurrence face of a Q-word. Within also checks the missing reduced targets. This is a logical simplification of a universal interface test. No claim about a fixed pair, runtime or native histories.

Two fresh Sol reviews at M503, costs unknown. Independent challenge reproduced the sharp length and width bounds with a single repeated label at the boundary. The challenge used only raw image sources. The formal family allows every narrow source of the same length. The type review confirmed per-word disjunction, universal scope of necessity, the stronger family for every n above k and failure on every cap at least two.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3722 from 0a2587ac482fe0c6c7113406c3dfe0e7e22265ec0f5008a8703f3c8fb958d997 to 54b1fdeb02dde46119f9570f8e1e09cb45cc59ecdf794ea4ee7c0b3ef4a5ddb5. Sync and all 2599 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historyrawcap_controls.py fresh snapshot rebuilt the RawCapLaw closure, 292 modules and 1423 named theorems under warnings as errors. Axiom counts overlap, with propext 1346, Classical.choice 1249, Quot.sound 1294 and 77 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historyrawcaplaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryRawCap.law
    python3.13 -B research/lean/historyrawcap_controls.py historyrawcap_law_control
    CHECK_CHANGED_FILES="$(vepo ls 54b1fdeb02dde46119f9570f8e1e09cb45cc59ecdf794ea4ee7c0b3ef4a5ddb5 research/lean)" vepo check

    python3.13 -B research/lean/historyrawcap_controls.py

Next test the boundary on acquired ranks.
