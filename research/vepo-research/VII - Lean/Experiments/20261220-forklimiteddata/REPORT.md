# Acquired ranks at different budgets

Acquire five ranks and check complete parent data from a disposable Vepo instance. Use sibling ports and their base. Check h=3 on the acquired graph and h=1 on the exact model projection. Insert a synthetic length-two path in each direction separately with h=2 and a length-three path with h=3. Count all endpoints. With k=4 the two positive cases should pass and each added path should fail. Compare independent rescoring with the Lean list and observer.

The extra paths and ranked queries are hypothetical. Only the original input and ID resolution came from Vepo. Replay can change the order and panel lengths.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope, antecedents and review

Round 2 Algebra's word observer returns the minimum sum and least ID or absence, with repeated visible inputs, zero self and unit directed edges. Foundations supplies the fixed-query viewpoint. The Possibility class here is agreement with one specified common-parent model through length k, not a general criterion for all longer continuations. Computation counts test words. To infer unlimited agreement choose a horizon from FORKCAP.md. The visible list has N≥2 distinct entries below B, proposed invisible parent i<B, length limit k≥2, and DAGs have at most h≥1 hidden IDs including i. Hidden IDs may exceed B. No adaptive or implementation cost claim.

[Goldman §5.1](https://people.csail.mit.edu/rivest/student-theses/phd-1990-goldman.pdf#page=89) formulates identification by teaching sequences. [Mulder and Novick](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=1) discuss repeated shortest distance profiles. This synthesis isolates a hidden-resource and rank-dependent minimum for directed graphs with lexical ties. See FORKLIMIT.md.

Fresh Sol independently derived the count with the same mixed-order correction. A second Sol noted that Fits counts hidden destinations only. Added LimitedSupport to prove the exact same price with both endpoints counted. A third fresh Sol checked that pruning removes hidden sources without incoming edges, retains every visible walk and transfers the criterion in the required direction. All three assignments recorded at M373, cost unknown.

The clean run acquired ports 4 and 3 with base 1. The full graph used two tests, and the projected model used one. Both length-two paths and the length-three path were detected.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3675 from 5830e6fab6883ac79374b44c948eaf9b26001f26f71899313fd205b33201c091 to 2184b244c3d52226d8c028273bb30123267e190f18376231de720c292703a40d. Sync and all 2141 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forklimited_controls.py fresh snapshot rebuilt the LimitedSupport closure, 479 modules and 2169 named theorems under warnings as errors. Axiom counts overlap, with propext 2060, Classical.choice 1894, Quot.sound 1978 and 109 axiom free. All five controls passed in this same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forklimiteddata/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkLimited.strictPrice
    python3.13 -B research/lean/forklimited_controls.py forklimited_native_control
    CHECK_CHANGED_FILES="$(vepo ls 2184b244c3d52226d8c028273bb30123267e190f18376231de720c292703a40d research/lean)" vepo check

    python3.13 -B research/lean/forklimited_controls.py

Next compare adaptive and fixed membership costs with marked losses.
