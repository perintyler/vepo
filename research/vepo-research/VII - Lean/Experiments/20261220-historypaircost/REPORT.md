# Joint path bound

PairRoute and PairDisjoint. Rank decreases at every fresh step. Any common departure site gives a cheaper candidate, so the two routes of a winning rival have total length at most the fresh count when old costs to that rival vanish. Of 8786 rival wins 98 attained this bound.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

## Width

HISTORYWIDTH.md. The observation in Round 2 is Same and the unrestricted continuation predicate is Substitutable. Full allows every equality pattern. Agree Full is Substitutable by taking identity naming and conversely applying the unrestricted result to the named input. For bounded unit rows the earlier full theorem identifies this with Pure, equality of old optimum ID and score including absence for every pure word of length at least two. This implies equality of reachability here. That last inference uses the unit conditions. Printed comparisons have finite boxes and a designated hidden edge. The witness graphs may require enlarging the exposed interface.

## Interface variation

See HISTORYINTERFACE.md. Fits bounds the common exposed set by a covering list. Bounded unit rows have a common numeric bound, specific to each comparison. Bound k counts old exposed IDs only. Arbitrary continuations and hidden vertices remain allowed. Each individual DAG tested is finite in the formal box model. HistoryInterface.law compares three universal conditions and does not decide any Rust call.

## Two-input lower bound

HISTORYPAIRCOST.md and HISTORYPAIREXACT.md. The witness uses sites 0 and 1 reaching self at zero and hidden ID 2 at C,C or C−1,C. C is at least two. With at least two exposed slots and two target parents an active target can see this change. A source of words of length at most two cannot see it through 2C fresh sites, regardless of branching. This proof uses unit edges on the fresh DAG. Old distances may be arbitrary subject to the hypotheses. The lower bound does not address arbitrary width-two words.

Sol challenged how the paths intersect, whether a hidden winner can enter via one root and how ties break. Sol independently confirmed the scope, including source list length, the retained observation and the need for a separate sufficiency argument. Costs unknown. The initial draft of the rival count attempted to unpack absent winners. The corrected count only considers winners, with absences checked separately.

This revision also contains the matching upper bound and executable minimum. Run the combined ten controls using historypairexact_controls.py. Acquisition uses local disposable Vepo histories. Simulated probes and theorems concern the mathematical model.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3781 from edd25f9a3d383c97305ee78b64a49bae97629f7b4788af9ca8b10e97aad6df87 to ebfe7d3474232619c2c4981965e04705ffb07867bb1403c623c384048095ab18. Sync and all 3199 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historypairexact_controls.py fresh snapshot rebuilt the PairProbeSolve closure, 548 modules and 2324 named theorems under warnings as errors. Axiom counts overlap, with propext 2222, Classical.choice 2071, Quot.sound 2143 and 102 axiom free. All ten controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historypaircost/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryPairProbe.decision
    python3.13 -B research/lean/historypairexact_controls.py historypaircost_joint_control
    CHECK_CHANGED_FILES="$(vepo ls ebfe7d3474232619c2c4981965e04705ffb07867bb1403c623c384048095ab18 research/lean)" vepo check

    python3.13 -B research/lean/historypairexact_controls.py

Next analyze old entry points.
