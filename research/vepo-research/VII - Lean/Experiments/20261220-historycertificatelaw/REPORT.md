# Joint completeness

CertLaw and CertPrint. The capped result is empty exactly when the implication holds at that cap. The global result is empty exactly when all caps pass. A returned pair is minimal in exposed size, with every source test passing and the displayed target failing. The expanded test driver initially exceeded Lean recursion depth. Loops preserved all 972 cases without raising the limit. Independent replay agreed on all 286 failures across all nine allowances.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Full certificate

HISTORYCERTIFICATE.md. HistoryCertificate.run refines HistoryArtifact.run with target probes. The capped version filters on exposed site count. A successful return prints a minimum exposed graph pair and one legal target continuation, with source agreement for all its own allowed continuations. Restriction to finite policy lists is essential for this implementation. These tests use Python shortest paths. The semantic proof does not yet link an executable report evaluator to the physical edge lists here.

A Sol critic emphasized preserving the order of all retained classes and testing an omitted first symbol. The proof uses the full selected input on the same original word in both histories. Another Sol reviewer checked all cap quantifiers, minimum size and the schedule bound. The reviewer initially doubted the parent bound. Prune.Narrow bounds every fresh parent list and the new CertPrint.both exposes this consequence directly, confirmed on follow-up. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3757 from a680f299a997ec91cbb40c720a9d1b33f47b3b68428b3eecd864bf0b9a3ad8b9 to b72b099929589e245e0f95c40d1f106baae4d84f36a473d1e36923c68a6043e3. Sync and all 2933 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historycertificate_controls.py fresh snapshot rebuilt the CertPrint closure, 454 modules and 2005 named theorems under warnings as errors. Axiom counts overlap, with propext 1915, Classical.choice 1779, Quot.sound 1845 and 90 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historycertificatelaw/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryCertificate.both
    python3.13 -B research/lean/historycertificate_controls.py historycertificate_law_control
    CHECK_CHANGED_FILES="$(vepo ls b72b099929589e245e0f95c40d1f106baae4d84f36a473d1e36923c68a6043e3 research/lean)" vepo check

    python3.13 -B research/lean/historycertificate_controls.py

Next test complete replay on acquired patterns.
