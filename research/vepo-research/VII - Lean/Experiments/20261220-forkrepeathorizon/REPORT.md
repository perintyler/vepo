# A precise bounded equivalence

RepeatNeeded and RepeatHorizon prove the joint verdict equivalent to pure agreement through N+r+1 under bounded unit rows, Domain, i below T, a chain index list containing the ports and length at least N+r. Acyclicity is unnecessary for this bounded comparison. The unrestricted classification additionally uses Fits, B≤T and the prescribed parameters.

On three ports and two middle groups, deletion with a detour changes the raw answer, a new shared parent changes the surviving answer, and a four-edge crossing changes the raw answer. Five edges escape. Independent comparison across 256 directed graphs checked 13312 pure scores including cycles, four positive verdicts and no discrepancy with the bounded predicate.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interface and limits

Round 2 Algebra supplies the joint raw and ordered maximal observations. Its repetition convention matters here. The Foundations question is fixed, the Possibility class bit is the decision, and the Computation cost of printing fresh rows is separate. See FORKREPEAT.md and FORKSLOTS.md. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) also sums over repetitions. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) provides context on query interfaces. Our claim is about distinct inputs of one joint query in this DAG family. No claim of absolute priority, row optimality or native implementation behavior.

The independent Sol challenge found a matching distinct budget and suggested a stronger conditional length bound with all ports later than i. That suggestion is a separate question. A fresh Sol type review confirmed the distinctions between the Domain upper bound, Space lower bound and Fits in classification. It also confirmed that outputs proves pointwise hits and that trimming removes the input isolation condition. Both assignments at M428, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3697 from d4d46f39127c16b4f8f789fca66a067f3f7797056c9e708bf3b2bf0b15c6f907 to accc06d2a1a5a311de9fd1da6a5d3cacf5b5bf854b83465fa9175e98bb24ea37. Sync and all 2358 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkrepeat_controls.py fresh snapshot rebuilt the RepeatTrim closure, 619 modules and 2629 named theorems under warnings as errors. Axiom counts overlap, with propext 2507, Classical.choice 2306, Quot.sound 2408 and 122 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkrepeathorizon/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkRepeat.decideLaw
    python3.13 -B research/lean/forkrepeat_controls.py forkrepeat_horizon_control
    CHECK_CHANGED_FILES="$(vepo ls accc06d2a1a5a311de9fd1da6a5d3cacf5b5bf854b83465fa9175e98bb24ea37 research/lean)" vepo check

    python3.13 -B research/lean/forkrepeat_controls.py

Next match the distinct lower bound.
