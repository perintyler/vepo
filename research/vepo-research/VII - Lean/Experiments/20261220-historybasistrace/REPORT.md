# A lower bound on one accepting trace

BasisReply and BasisTrace. Ask about any per-pattern predicate, universally answered over Q. Compare Q equal to the minimal list with each single deletion. Changing the reply requires the removed pattern to be the only failure. A single question therefore earns at most one label. Each deletion needs its own label on the positive trace, even if later queries depend on previous replies. Check 2048 singleton impact cases.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryShape.Named fixes the equality pattern, Seen quantifies over its injective namings and Key compares old optima after arbitrary relabeling. HistoryCover.Agree combines the permitted patterns. Dominates tests implication on every bounded pair with a common interface. Foundations supplies the question family perspective, Possibility the criterion for an adequate observational partition and Computation the distinction between sample replay and universal validity. See HISTORYCOVER.md and HISTORYSHAPE.md. [Linear scalarization](https://roijers.info/pub/slides_faim.pdf) motivates comparison at normalized weights. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) permits repeated input sites. No priority or native realization claim.

## Interface

See HISTORYBASIS.md for the plan and its limits. [Angluin](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) motivates explicit query interfaces. [Dorfman](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. The negation of a reply here is an OR over failing members. Cost counts answers, ignoring all computation of agreement. This is a model question for Round 2. No claim that Vepo itself answers these queries.

Two fresh Sol reviews at M478, costs unknown. First challenge independently found the full-list transcript argument and flagged that the domain must include deletions, possibly the empty list. Type review confirmed arbitrary per-pattern tests in the lower bound, deterministic worst case, bounded unit rows, local independence given equivalence, existential basis selection and a concrete plan for any given basis.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3715 from 8675f61beb1c1b48ae6a577a22ec4eb24bf4b56eae90a6ac2402a76e10e7a6d0 to 7606ff7833b11a11cab84c79ddea3dbeecb97774c0a5118b22f041bfe0ba100c. Sync and all 2533 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historybasis_controls.py fresh snapshot rebuilt the BasisLaw closure, 267 modules and 1316 named theorems under warnings as errors. Axiom counts overlap, with propext 1242, Classical.choice 1152, Quot.sound 1194 and 74 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historybasistrace/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryBasis.law
    python3.13 -B research/lean/historybasis_controls.py historybasis_trace_control
    CHECK_CHANGED_FILES="$(vepo ls 7606ff7833b11a11cab84c79ddea3dbeecb97774c0a5118b22f041bfe0ba100c research/lean)" vepo check

    python3.13 -B research/lean/historybasis_controls.py

Next implement the query plan.
