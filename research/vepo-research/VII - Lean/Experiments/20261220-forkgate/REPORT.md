# Every old winner can agree while substitution fails

GateBit.gate and reference turn a scheduled mixed word of length n into the test for the designated invisible i winning at cost at most n. Since every occurrence pays at least one, the test gives agreement with the model's exact scored response. An absent winner fails. The mixed premise matters on a constant word, where the visible port wins at zero.

GateAlias.alias and GateExample.separation compare 1→0,2→0 with 1→0,2→3,3→0. On mixed words only 0 is common. On constant words the port wins. The detour changes every mixed minimum by the multiplicity of 2. The theorem quantifies over all words and targets for Picks and proves opposite observations for [1,2] after either extension. Picks is false on short words. The example theorem also proves failure of class membership for the detour. Python checked 252 old word pairs through length seven and compared 28 pairs to Lean.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and prior art

Round 2 Algebra supplies the visible word comparison with repeated IDs, unit directed edges, zero self and least ID on score ties. A fresh extension may have its own root. A hypothesis that every fresh vertex reaches the old graph would exclude this construction. Foundations motivates continuation tests, Possibility asks for one class decision and Computation accounts for emitted rows and edges. The [median profile definition on pp. 4–5](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) also adds distances with multiplicities. Here paths are directed and may be absent. A single additional competitor translates the total into an observable bit. [Goldman §5.1](https://people.csail.mit.edu/rivest/student-theses/phd-1990-goldman.pdf#page=89) uses teaching sequences. The test list here checks a specified substitution class with sequential graph augmentation. No absolute novelty claim.

A fresh Sol proposed private arms for each occurrence and using an odd score after doubling. Sharing a chain and putting the root directly under one tip reduces the footprint. No claim for the proposed alternate old attachment. A second Sol read the types, confirmed conditional membership and separation and emphasized three limits. The concrete observer uses numeric order, valid means unreduced inputs at each step, and exact cost is for this construction. Neither minimality among unrestricted extensions nor Rust correspondence follows. Both assignments at M383, costs unknown. See FORKGATE.md for the interface, assumptions and one replay example.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3678 from 7b39347b764e6e1023e0bf0262034fad37ab56a3edf88869aa650efefce86f14 to be2198d82d5abe3d7a489eab0e657ac169bf5bdfa04855ad4d02237fbc113d3f. Sync and all 2177 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkgate_controls.py fresh snapshot rebuilt the GateExample closure, 501 modules and 2245 named theorems under warnings as errors. Axiom counts overlap, with propext 2135, Classical.choice 1965, Quot.sound 2049 and 110 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkgate/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkGate.separation
    python3.13 -B research/lean/forkgate_controls.py forkgate_bit_control
    CHECK_CHANGED_FILES="$(vepo ls be2198d82d5abe3d7a489eab0e657ac169bf5bdfa04855ad4d02237fbc113d3f research/lean)" vepo check

    python3.13 -B research/lean/forkgate_controls.py

Next check a smaller shared competitor.
