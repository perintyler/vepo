# One label against the rest

BinarySplit and BinaryCommon. A length bound B for all such splits yields a valid length for the original word, the least common multiple from one through B. BinaryCap.shrink uses the all-distinct representative bound to control every projected face in the other direction. For 1771 mixed profiles the least common multiple of individual reduced lengths gave the full reduced length. Counts 3,5,22 have full length 30 but every mixed image on up to two symbols has a representative of length at most 15. This numerical comparison is a control.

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

Two fresh Sol reviews at M508, costs unknown. The challenger gave a finite profile argument from bounded singleton shares and independently flagged unequal numerical bounds under projection. The formal proof instead constructs a common multiple and a word of that length. Separate type review confirmed arbitrary targets, a constant decision below two entries, conversion of the decision tree to a bounded list of fitting probes and the noncomputable replies. The least common multiple is sufficient and can be larger than needed. The proof gives no time bound for answering or synthesizing arbitrary queries.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3724 from 54b1fdeb02dde46119f9570f8e1e09cb45cc59ecdf794ea4ee7c0b3ef4a5ddb5 to 65511c29539521599f236e30d53cbbdeaecdac6f6a8112b3d705df43cbd34e9f. Sync and all 2612 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historybinary_controls.py fresh snapshot rebuilt the BinaryCapLaw closure, 293 modules and 1438 named theorems under warnings as errors. Axiom counts overlap, with propext 1361, Classical.choice 1265, Quot.sound 1309 and 77 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the saved private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historybinarysplit/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryBinary.law
    python3.13 -B research/lean/historybinary_controls.py historybinary_split_control
    CHECK_CHANGED_FILES="$(vepo ls 65511c29539521599f236e30d53cbbdeaecdac6f6a8112b3d705df43cbd34e9f research/lean)" vepo check

    python3.13 -B research/lean/historybinary_controls.py

Next relate the result to capped printed tests.
