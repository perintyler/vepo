# A rank-independent crossing cutoff

SkewLaw.law gives an iff under bounded unit rows, Domain, i<T and all ports in the index list. Require the direct links and shared-parent condition, no recorded path of length at most K between distinct ports and K≤L+2. SkewLaw.collapses uses Fits for the implication to unrestricted membership with K=h.

Test 549 graphs including loops and crossings of lengths one through six at cutoff five. All bounded predictions matched, with 11 positive verdicts. A return from i through four additional hidden ranks to a port gives a crossing of length six. It passes the bounded test and fails unrestricted membership. The cycle violates Fits.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and comparison

Round 2 Algebra defines the two observations including repeated positions. Foundations motivates charging one fixed query. Possibility supplies the class decision perspective. Computation motivates the separate check on printed inputs and rows. See FORKSKEW.md and FORKWEIGHT.md. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) supports distance sums on repeated positions. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes answer interfaces. The new result simultaneously attains the two budgets with mixed rank order in the stated model. No assertion of absolute priority, minimal row count or native realization.

An independent Sol derived the same omitted-port distance threshold K+2 and identified the equality case for either rank. A fresh Sol reviewed the formal strict cutoff, the inclusive chain bound, the equality branch at C=N, the need for Fits in the unrestricted theorem and the distinct-input cap. Both recorded at M438, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3699 from e16079086aeb892698690fdaeadd99af2de433d2b45817f29eabab08717c103e to 08ec3025a8482cc8d600d3153b615d83208b5ff8feb3120fe875357c6934b43b. Sync and all 2393 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkskew_controls.py fresh snapshot rebuilt the SkewRun closure, 640 modules and 2684 named theorems under warnings as errors. Axiom counts overlap, with propext 2561, Classical.choice 2355, Quot.sound 2460 and 123 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkskewreach/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkSkew.check
    python3.13 -B research/lean/forkskew_controls.py forkskew_cross_control
    CHECK_CHANGED_FILES="$(vepo ls 08ec3025a8482cc8d600d3153b615d83208b5ff8feb3120fe875357c6934b43b research/lean)" vepo check

    python3.13 -B research/lean/forkskew_controls.py

Next complete the minimum length proof.
