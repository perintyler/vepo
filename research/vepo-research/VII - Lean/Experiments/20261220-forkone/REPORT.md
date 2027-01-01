# One combined cutoff

OneBackup gives each port one preferred source and every other source at one extra step. OneScore.law combines this block with the all-but-one block of length L containing each visible label exactly once plus distinct padding. For an invisible candidate the baseline total N+L before the final tip shifts is attainable exactly for an ID directly shared by all ports. A visible candidate saves one step on its own preferred source. The combined criterion tests crossings through L+1 with the original ID tie rule.

OneRule.rule shows why the smaller-parent condition collapses. A smaller hidden parent shared by two ports but missed by a third requires at least two hidden slots including i and some invisible j<i. With ports 2,3,4 and i=1 add 2→0 and 3→0. The forced single packet gives 13 to 0 and 12 to 1, missing this fault. The scheduled pair rejects it.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Definitions and comparison

Round 2 Algebra supplies rank order, multiplicity, zero self, unit directed edges, all legal continuations and observations including absence. One question appends an arbitrary legal late finite graph, reads a word of length at least two and may inspect winning ID and total. The upper bound needs only the predicate that i wins. The reference links each visible port directly to i. There are N≥2 distinct visible IDs and an invisible i, all below B≤T. Bound restricts the destinations of visible walks to ranks below T. Lower ranks are natural numbers, so gaps below i matter. The hidden cover consists of i and fewer than h other IDs, h≥1.

[Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) separates query interfaces for exact learning. [Dorfman 1943 pp. 436–437](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) pools tests. Here the observations are realized by an explicit directed continuation. Foundations motivates fixed tests, Possibility gives the class decision and Computation asks for cost. The earlier two-question theorem left the complement open. This cycle gives the full piecewise price including the cyclic domain. No absolute novelty claim.

A fresh Sol independently proposed singleton and exclusion tips, fallback paths and a root. Its initial direct crossing analysis needed longer words for indirect crossings. It subsequently proposed padding by h and a long shared delay. I ended that challenge once it supplied the alternatives. The checked construction omits the unavailable port entirely and pads only to the specified horizon. A second Sol audited the types and confirmed the exact domain distinctions, isolation requirement and absence of native runtime guarantees. Both assignments at M393, costs unknown. See FORKONE.md and FORKPOOL.md.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3683 from fdb1c4864c5eac58d009b399b8934deab713b313541956acc402117edd9711db to 47338d5e7195832630c1dde85a50e828c4397dd8325a4443f51b3b3cce86f1ef. Sync and all 2222 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkone_controls.py fresh snapshot rebuilt the OneBill closure, 532 modules and 2355 named theorems under warnings as errors. Axiom counts overlap, with propext 2238, Classical.choice 2060, Quot.sound 2148 and 117 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkone/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkOne.bill
    python3.13 -B research/lean/forkone_controls.py forkone_score_control
    CHECK_CHANGED_FILES="$(vepo ls 47338d5e7195832630c1dde85a50e828c4397dd8325a4443f51b3b3cce86f1ef research/lean)" vepo check

    python3.13 -B research/lean/forkone_controls.py

Next verify the combined fresh graph.
