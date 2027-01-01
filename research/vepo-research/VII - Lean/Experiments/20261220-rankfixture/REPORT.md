# Strict probes with native labels

The disposable fixture uses a Git seed, two unary siblings with separate file edits, further guarded unary edits and binary Vepo compose. All old IDs, generated IDs, parent multisets, distinct leaf inputs, incomparable parents and common candidate costs are checked on the local graph. The exact graph instructions and full observed IDs are in ballot_native_control.py and trace.log. Native lexical order breaks ties. Independent BFS results agree with minimum lengths obtained by enumerating paths in the model. Numeric structural labels associate the vertices with the native IDs. The old winners in the strict examples are unique by cost.

For [0,1], the old root cost 16 and lost to 15 at cutoff one, then beat 17 at cutoff two. At cutoff zero [0,0] gave 12 against 13 and the singleton test gave 6 against 7. In the first unscaled trace the native fresh ID won an 8 versus 8 tie. Its outcome may vary across reruns. The four strict checks passed with actual labels, and every common candidate matched the model. A machine-checked graph readback remains open.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and comparison

Round 2 Algebra becomes Envelope.Bound, Path, Sum, Best, Pure and Substitutable. A target can be a hidden structural ID below B. The observable is one membership bit per target. Valid queries require at least two fresh distinct fringe vertices. Every fresh vertex names one or two parents with no duplicates and no reach between different parents, uniformly across bounded rows. Maxima leaves these words intact. Late is a condition on structural identities, independent of priority. The common visible interface and stable old-target comparisons remain necessary modeling choices. Arbitrary missing and multiple lengths are allowed. UnitRows suffices to recover visible reach for full substitution.

Round 2 already doubled words against a competing root. Here the fresh rival has an old attachment, private relays avoid comparable parents, and neither history needs to know the other's tie choices for the strict request family. [Erickson, Fox and Lkhamsuren](https://ekfox.web.illinois.edu/publications/holiest/holiest.pdf#page=1) discuss lexicographic perturbation for paths and flows. Our ambiguity concerns tied common candidates. We change the query to remove dependence on the affected priority comparisons. No general novelty claim.

A fresh Sol challenger derived the common-policy result, strict doubled gap and the aggregate boundary for two policies independently. Another fresh Sol inspected the types, confirmed the local target rule, quantifiers, singleton caveat, one-sided readiness and cache assumptions. Charges recorded once at M303, resources unknown. Executable controls distinguish theorem, finite evidence and measured CLI graph shape. The native reads include actual IDs and parent lists, with all scoring external. No general reachability of requested shapes in the product, payload preservation, internal comparison, production cache capacity, measured saving or deletion rule is proved.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3647 from 8da860d980a266441a765162d59750e9530e23116ef7a9c44e69635686bbfa37 to 582d62caa46eae5556ba50ee8866659bb1d84216edc8bc581e1e41507ab86ba5. Sync and all 1887 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The selected BallotJoint dependency closure replayed 128 modules with 593 named theorems under warnings as errors. Axiom counts overlap, with propext 550, Classical.choice 512, Quot.sound 528 and 43 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-rankfixture/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.Ballot.reuse
    python3.13 -B research/lean/ballot_native_control.py
    CHECK_CHANGED_FILES="$(vepo ls 582d62caa46eae5556ba50ee8866659bb1d84216edc8bc581e1e41507ab86ba5 research/lean)" vepo check

    python3.13 -B research/lean/ballot_controls.py

Next certify the extracted graph scores in Lean and isolate the remaining extraction obligations.
