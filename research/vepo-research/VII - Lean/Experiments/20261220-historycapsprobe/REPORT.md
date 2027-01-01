# A mixed query at its original size

BudgetRails through BudgetCut use two chains with interleaved ranks, one per side, meeting at B. First label on one side, all other labels on the other. At every queried tip x the old path costs one plus its old cost. Only the root can compete from the fresh region. Its excess over length is the sum of clipped attachment depths. railThreshold compares that total inclusively because all old candidates precede B. matchTotal chooses the old shortest contributions clipped at the winning cost and recovers that cost exactly.

With two equal-cost arms and a single subdivision the four occurrences distinguish root from ID 0. A shared nearer parent masks the subdivision. Reusing one child for a constant word selects itself at zero. Lean supplied the parents and an independent BFS supplied scores.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Correspondence and limits

Round 2 Algebra opening definition maps ID order to Nat, exposures to rows, extensions to Legal and Separate, ordered reduction and both ID observations to Same. HistoryCaps.Fits limits distinct queries and positions. SameAt and PureAt restrict the contextual and old tests. See HISTORYCAPS.md. Foundations motivates budgeting queries, Possibility identifying a sufficient key and Computation the distinction between proof and executable acquisition. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) motivates retaining multiplicities. The released report compares [linear scalarization](https://roijers.info/pub/slides_faim.pdf) and [distance preserving minors](https://www.ccs.neu.edu/home/hlnguyen/papers/dpminor.pdf). Here even the set of profiles used for score recovery is restricted. No novelty or native realization claim.

A fresh Sol challenge independently proposed one private path per label and a separate pair for constants, and identified the free-stop issue. A separate Sol type review confirmed the common cut, arbitrary old relation, existential interface reach including diagonal, both input counts, unbounded extension size, ID-only observations and history-dependent probes. It gives no universal finite panel, termination or complexity guarantee. Both assignments at M453, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3706 from d7234cf5dcaefd868e4988da0342b87ba521a0b664e7490be36672f13481d6bf to 617fbf4bb09adf4ae7c92cfae843d1a51f1312cb7657c719ebcdd187c931dba1. Sync and all 2451 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The historycaps_controls.py fresh snapshot rebuilt the BudgetLaw closure, 110 modules and 533 named theorems under warnings as errors. Axiom counts overlap, with propext 503, Classical.choice 468, Quot.sound 482 and 30 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-historycapsprobe/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.HistoryCaps.law
    python3.13 -B research/lean/historycaps_controls.py historycaps_probe_control
    CHECK_CHANGED_FILES="$(vepo ls 617fbf4bb09adf4ae7c92cfae843d1a51f1312cb7657c719ebcdd187c931dba1 research/lean)" vepo check

    python3.13 -B research/lean/historycaps_controls.py

Next resolve constant words and the full equivalence.
