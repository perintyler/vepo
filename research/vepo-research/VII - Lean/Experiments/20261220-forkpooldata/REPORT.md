# Recompute both bits over acquired data

PooledEmit connects printed edges to walk semantics. PooledRun.check uses Fits and checkCycles uses a hidden cover. Both need a bound on visible rows, an isolated source interval and i below T. PooledCost counts N+3 and max(N,k) rows, 2N+2 and N(max(N,k)−1) edges. The first packet has a fresh root, the second allows multiple old parents, possibly comparable on a failing input. No binary-width or live-attachment claim.

Use five disposable Vepo IDs and their full parent relation. Siblings agree and a sibling paired with a grandchild via the other sibling fails. Then shift ranks up by one, reserve 0 as a smaller hidden ID and add a synthetic third sibling at 6. The expanded case passes, and deleting a direct link, adding a smaller shared parent, or adding a visible crossing each fails. Both winner bits were independently scored on each cumulative graph. Only original graph acquisition used Vepo. Extensions, variations and scores are modeled. No runtime or Rust conformance claim.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interpretation and closest methods

Round 2 Algebra uses zero self distance, directed unit edges, multiplicities and lexical winner order. Visible parents and earlier fresh IDs are permitted. A new root may be parentless. Foundations motivates comparing continuation questions, Possibility asks for a single equivalence class decision, Computation motivates separate counts for queries, rows and edges.

[Dorfman 1943 pp. 436–437](https://jhanley.biostat.mcgill.ca/bios601/Likelihood/Dorfman1943PooledTests.pdf#page=2) uses a group observation to combine many individual tests. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes query types for exact learning. Here a directed extension realizes a pooled observation by graph distances. There is no primitive group OR or counterexample oracle. The new result relative to the old word interface is a constant two questions, even when the old scored schedule needs quadratically many. The second packet can still cost quadratically many edges. No absolute priority claim.

A fresh Sol initially argued a pair lower bound by excluding fresh paths to old hidden IDs. A fresh tip can reach a hidden ID through a visible parent. On correction Sol independently obtained the all-but-one design and the deletion obstruction, plus a different first-question proposal. The latter is unverified. A separate source audit by Sol confirmed that optimal concerns fixed questions over T-bounded exposed rows of Small DAGs, and that the cumulative packet and cycle theorems have their own assumptions. No packet-specific or cyclic lower bound claimed. All three assignments at M388, costs unknown. See FORKPOOL.md for commands and scope.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3680 from be2198d82d5abe3d7a489eab0e657ac169bf5bdfa04855ad4d02237fbc113d3f to fdb1c4864c5eac58d009b399b8934deab713b313541956acc402117edd9711db. Sync and all 2199 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkpool_controls.py fresh snapshot rebuilt the PooledCost closure, 516 modules and 2301 named theorems under warnings as errors. Axiom counts overlap, with propext 2185, Classical.choice 2010, Quot.sound 2096 and 116 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkpooldata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkPool.costs
    python3.13 -B research/lean/forkpool_controls.py forkpool_native_control
    CHECK_CHANGED_FILES="$(vepo ls fdb1c4864c5eac58d009b399b8934deab713b313541956acc402117edd9711db research/lean)" vepo check

    python3.13 -B research/lean/forkpool_controls.py

Next close the one-question cases.
