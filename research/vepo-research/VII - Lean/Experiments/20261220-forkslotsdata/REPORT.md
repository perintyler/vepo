# Execute at saturation

SlotRun.check certifies filtered evaluation with the cover, while wide needs no given hidden cover when h≥T−N. Both depend on bounded exposure, a DAG and the remaining domain assumptions. This gives a decision under hypotheses, without a runtime contract validator.

Acquire five labels and all parent edges from a disposable Vepo repository. Test two port choices and a simulated third branch with clean edges, with an alias and with a new crossing. Independent membership agrees on all five. Without filtering the alias changes the reduced winner. Only the old ID order and edges were acquired from Vepo.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and prior work

For the joint raw and ordered maximal lists of Round 2 Algebra, charge positions per fixed query as motivated by Foundations. The bit identifies the Possibility class in the specified family. Computation motivates separately verifying the printed extension. See FORKSLOTS.md and the preceding FORKLADDER.md. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) allows repetition. [Dorfman 1943](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) and [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) provide context on grouping and query interfaces. Here both observations come from one extension. The new rank restriction concerns available vertex labels. No general claim of priority or native ID realization.

An independent Sol proposed the same effective budget, counting spare ranks other than i and adding one. Its pooled upper bound left a position gap. A separate Sol checked the hypotheses and distinctions between raw Exact and joint Same. Even at saturation the executable still assumes Bound and acyclicity. Costs unknown, both recorded at M423.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3696 from 9d8e1945a66aaf1b554b1f538d64525afba950fcb9425fa1c7142e1f8eb381ad to d4d46f39127c16b4f8f789fca66a067f3f7797056c9e708bf3b2bf0b15c6f907. Sync and all 2340 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkslots_controls.py fresh snapshot rebuilt the SlotRun closure, 608 modules and 2599 named theorems under warnings as errors. Axiom counts overlap, with propext 2477, Classical.choice 2280, Quot.sound 2380 and 122 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkslotsdata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkSlots.wide
    python3.13 -B research/lean/forkslots_controls.py forkslots_native_control
    CHECK_CHANGED_FILES="$(vepo ls d4d46f39127c16b4f8f789fca66a067f3f7797056c9e708bf3b2bf0b15c6f907 research/lean)" vepo check

    python3.13 -B research/lean/forkslots_controls.py

Next derive the exact number of distinct input IDs.
