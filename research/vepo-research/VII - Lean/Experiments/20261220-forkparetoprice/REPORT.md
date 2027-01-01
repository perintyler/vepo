# The exact joint budget

ParetoSense through ParetoExact give two iff results each for deciding and separating under Space and B≤T. Take K=min(h,T−N) for DAGs and one more with returns. Below 2N distinct labels impossible. At exactly 2N the price is 2N for K≤N and N(K−N+1)+m otherwise, m counting later ports. From 2N+1 up it is N+max(N,K−1) if m=0 and N+max(N,K) otherwise. Hence one extra always suffices and sometimes saves nothing. Checked 1920 offers and 18 three-way decisions after annotating the packet type in the Lean test expression.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Sources and limits

Round 2 Algebra gives raw and ordered maximal observations with ID ties. Foundations motivates a fixed question budget, Possibility the yes/no class and Computation separate testing of a printed continuation. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) includes repetitions in the distance sum. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) gives background on alternative query interfaces. Here repetitions affect one half of a joint observation. The budget counts labels and positions in its input. Extension size is free. See FORKPARETO.md, FORKRETURN.md, FORKSKEW.md. No priority or general native realization claim.

An independent Sol also found the 2N+1 bound and suggested a different placement of the additional tip. The checked version leaves it in the maximal word. A fresh Sol type audit confirmed the Space and B≤T price scope, possible equality of the prices, conditional joint and spec, supplied for actual counts and the distinction between Through M+1 and detects at K. Both assignments at M448, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3704 from 9c41dd43b5bf1e90238a5f28a6596d684582285aa08a2d8027fa4f91ac60f9f1 to d7234cf5dcaefd868e4988da0342b87ba521a0b664e7490be36672f13481d6bf. Sync and all 2434 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkpareto_controls.py fresh snapshot rebuilt the ParetoRun closure, 667 modules and 2758 named theorems under warnings as errors. Axiom counts overlap, with propext 2635, Classical.choice 2423, Quot.sound 2529 and 123 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkparetoprice/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkPareto.spec
    python3.13 -B research/lean/forkpareto_controls.py forkpareto_price_control
    CHECK_CHANGED_FILES="$(vepo ls d7234cf5dcaefd868e4988da0342b87ba521a0b664e7490be36672f13481d6bf research/lean)" vepo check

    python3.13 -B research/lean/forkpareto_controls.py

Next run the offers on acquired ranks.
