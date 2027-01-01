# The only candidate with a new winning score

ForkToll.shift adds k internal vertices with ranks in [B,B+k). Their placement assumes B+k≤T and k<h. Pruning handles old sources outside the hidden cover without changing exposed rows. In replaceSum a path to a new hidden candidate is replaced by one to i, which beats it on ties. Every other destination except y stays attainable at the same or a better cost on the model. Thus any newly winning record requires y with a previously unattainable total. The argument permits an improved score even if the ID stays the same.

The 48 graphs include every ordered port pair, four positive internal lengths and two endpoint orders. Lean printed the same chain as the independent builder. All 96 comparisons at and just above the tie length matched the prediction.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interfaces and methods

Round 2 Algebra supplies the raw word and ordered maximal-list comparison. ForkExit.records also compares exact winning scores and is sufficient for observation equality. Foundations motivates the fixed question. Possibility motivates the class bit and Computation the number of repeated input positions. See FORKTOLL.md for assumptions, an example and nonclaims. We extend the earlier ForkHorizon.exampleGraph lower witness from pure words to arbitrary joint questions, using the ForkExit singleton and omission theorems.

The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) motivates a sum over repeated positions and [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) distinguishes query interfaces. The extra resource here is length within one fixed question. The bound combines compulsory disjoint nearest-port sets and the extra toll for a visible endpoint reached through hidden vertices. No general novelty claim.

A fresh Sol confirmed the two lexical cases and invariance of the cut. It proposed a contradiction using two different sources and a hypothetical endpoint cost array for the all-earlier layout. We obtain a direct one-source argument using one surviving omission in addition to N−1 singleton witnesses. Its proposed zero-slack padding alone does not realize all required omissions. A second Sol checked the type surfaces and the conditional exact-record conclusion, emphasizing the space between B and T, occurrence counting and the open upper question. Both assignments at M413, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3691 from 6ce45c278aaefc48df5b0e793af2c4cd3bf4e7d4060491f4aec34d2818c2c3a2 to a1a47740cd61f4546ac082c0de7e02d97b5040e396a437112901468ee83366c3. Sync and all 2295 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forktoll_controls.py fresh snapshot rebuilt the TollPrice closure, 577 modules and 2503 named theorems under warnings as errors. Axiom counts overlap, with propext 2381, Classical.choice 2190, Quot.sound 2286 and 122 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forktollroute/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkToll.interval
    python3.13 -B research/lean/forktoll_controls.py forktoll_route_control
    CHECK_CHANGED_FILES="$(vepo ls a1a47740cd61f4546ac082c0de7e02d97b5040e396a437112901468ee83366c3 research/lean)" vepo check

    python3.13 -B research/lean/forktoll_controls.py

Next charge positions for a long jump.
