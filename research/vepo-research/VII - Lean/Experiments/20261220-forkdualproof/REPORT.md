# Distinguish calls from questions

ForkDual.twoFields uses the length of the upper list. dagCall uses h+1 where the hidden cover counts i, cycleCall uses h+2 without reserving i if absent. The class is defined by unrestricted substitution. gap separates the two-winner observer from one scored question when an earlier hidden parent and three visible ports are available. This does not lower-bound all acquisition interfaces.

ForkDual.noise proves 2f+e+1 is the exact number of fixed or adaptive Boolean attempts for repeatable joint calls on the DAG domain. There are f silent flips and e marked erasures globally. This covers neither partial field corruption nor mutations between calls. Controls reproduce the false positives one position short in both domains and exercise four Boolean fault budgets.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Observer and methods

Round 2 Algebra supplies visible continuations, comparison IDs and the first-occurrence maximal list. ForkDual.call uses its two comparison fields. Foundations compares decision trees, here restricted to a fixed interface. Possibility motivates the class bit, and Computation the number of positions, fresh nodes and attempts. See FORKDUAL.md for exact assumptions and a replayable example. Fresh labels are assigned ranks under a separation hypothesis. We do not supply an implementation that realizes those ranks in Vepo.

The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) uses sums and repeated inputs. [Dorfman 1943](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) illustrates pooling. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes question interfaces, and [Dagan, Filmus, Kane and Moran 2018](https://www.cs.toronto.edu/~yuvalf/Lies.pdf#page=1) discuss lies. In this library DoubleObserver already uses both outputs for a specific family. Here one fixed call decides the full bounded common-parent class by coupling a direct-edge test to a pooled test. No priority claim.

A fresh Sol independently proposed the two layers with k=h+2. The DAG proof saves a position when h+1≥N. Another Sol reviewed the types, especially the separate scores interface in gap, the noncomputable abstract question in noise, and the externally supplied placement conditions on printed rows. Both assignments at M403, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3687 from 88fc24f98b65e0c5dc5e80980b0b0b1f852f54b8c1481b406665eefc1e406edb to 2a04b1352dd02525b3d18f36733a8d0c704259680e6156ef68d3b19ea597f4e5. Sync and all 2264 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkdual_controls.py fresh snapshot rebuilt the DualNoise closure, 560 modules and 2449 named theorems under warnings as errors. Axiom counts overlap, with propext 2328, Classical.choice 2139, Quot.sound 2235 and 121 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkdualproof/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkDual.noise
    python3.13 -B research/lean/forkdual_controls.py forkdual_gap_control
    CHECK_CHANGED_FILES="$(vepo ls 2a04b1352dd02525b3d18f36733a8d0c704259680e6156ef68d3b19ea597f4e5 research/lean)" vepo check

    python3.13 -B research/lean/forkdual_controls.py

Next check a printed extension.
