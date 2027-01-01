# Fresh acquisition for arbitrary panels

ForkPlay.play constructs a tree returning a Boolean vector on any list of selected tests with a prefix accumulator. A successful bit advances the list. A marked loss advances the fresh block and consumes one retry. Both reduce the trial budget. At exhausted erasure budget the unused failure branch may simply stop. Rising gives disjoint ranges along each executed path. ForkPopulation.population proves this uniformly over all listed graphs and allowed policies for d+e trials with d selected panel entries. It also supplies a fixed Spaced list of d(e+1) requests. Any inequivalent pair differs on a panel entry, whose e+1 copies cannot all vanish.

These are upper bounds on acquisition of a class key with a known population. They permit repeated populations, arbitrary input orders and empty panels. They do not identify a raw graph within a class. Controls recovered generated keys on 184 adaptive mask cases and preserved partitions on 232 fixed masks. When every answer disappears all distinct classes collide. Neither independent losses nor backend allocation of a requested fresh range follows from the proof.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and sources

Use the Round 2 Algebra model with unit parent edges, zero reflexive distance, repeated word entries, sum score and smaller natural ID on ties. Missing common ancestors yield absence. Old visible ports are 0 and 1. The label 0 denotes a separate empty graph, and each variant i from 2 through n+1 has precisely (0,i) and (1,i) as edges. They are distinguishable by the visible mixed word. Foundations' observations here are questions asking whether one old target wins. Stable requests have safe bounded-parent extensions, distinct fresh tips, and answers independent of all policies preserving old target order on every bounded row. Pairwise separation implements the history part of Possibility's distinguishing key. The Computation connection is to trial acquisition for Panel.reuse, which separately requires the status function and storage inequalities. A permanently missing entry need not satisfy any finite erasure promise.

[Angluin, Queries and Concept Learning §2.1](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) gives the singleton adversary. [Forney, Principles of Digital Communication II §8.2](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/bb895c1dee9ce0b39d6846e0aa984981_MIT6_451S05_FullLecNotes.pdf#page=99) describes the standard puncturing argument for marked erasures. Here we identify which splits late graph questions permit, construct stable witnesses, and derive exact trial costs in that language. No general novelty claim. See FORKBITS.md.

Fresh Sol suggested a baseline witness with one original input. Its original adversary needed a correction because the baseline can be eliminated. We prove the bound for whichever candidates survive, and construct a stronger witness satisfying the fresh-tip and safety conditions. A different fresh Sol checked all sixteen modules and confirmed the scope of the costs, direct observer, existential schedules, and disjointness only along a branch. Both reviews charged once at M338, model costs unknown. A draft of repeatCost expanded the concrete graph comparison and exceeded the local draft limit. Abstracting to two Boolean maps removed that dependency. No change to the statement on graphs.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3660 from 4ec94ba4ba433bd31ef350f49e1b57b152bb346e1d013ca35ce1269fbba45fc8 to c518dec1c8973bd6fbb67c8b239db3c2597eab20d8f179f75b537bb1d6b6bb61. Sync and all 2010 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The ForkPopulation closure rebuilt 373 modules with 1741 named theorems under warnings as errors. Axiom counts overlap, with propext 1649, Classical.choice 1538, Quot.sound 1591 and 92 axiom free. All five controls passed. Evidence identifies the private proof inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkupper/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkTests.population
    python3.13 -B research/lean/forkbit_controls.py forkbit_adaptive_control
    CHECK_CHANGED_FILES="$(vepo ls c518dec1c8973bd6fbb67c8b239db3c2597eab20d8f179f75b537bb1d6b6bb61 research/lean)" vepo check

    python3.13 -B research/lean/forkbit_controls.py

Next check the full observer on a disposable fork.
