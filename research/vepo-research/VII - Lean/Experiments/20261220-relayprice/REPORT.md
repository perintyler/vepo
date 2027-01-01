# Compensating the price of a private edge

For n positions and nominal cutoff s, RelayPrice.classify separates old sums with offset 2n before leaf cloning from the fresh lower bound n+s and any strictly more expensive alternatives. RelayThreshold.price gives exactly m+n≤s for an old winner of score m. Choosing s equal to the requested cutoff plus n solves the problem. Cloning the test positions adds n on both sides.

All 4,800 adjusted comparisons passed. Omitting the adjustment missed 1,306 positives. With two copies of old 0 at s=2, the correct cloned winner costs 6. Sharing the two relay vertices allows one fresh candidate to win at cost 4 even though the parents remain incomparable. A draft Python local argument shadowed a constructor name and was renamed before the recorded test.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope

Algebra's fixed finite interface becomes Envelope.Bound. Old rows contain arbitrary attainable natural lengths including missing and multiple values. Paths through fresh vertices count edges. Before orders by total cost then lexical ID. A pure word over exposed sources counts repetitions and has at least two positions. The target may be any ID below the bound, including hidden ones. Legal requires finite support and a topological rank. Numerical ID and topological rank play different roles. Late puts fresh labels above all old ones. UnitRows gives self length zero and rules out off-diagonal zeros.

[Aho, Garey and Ullman, Theorem 1](https://www.cs.tufts.edu/comp/150FP/archive/al-aho/transitive-reduction.pdf#page=3) address redundancy at fixed reachability for finite acyclic graphs. Removing a redundant edge can change distance. Here we change the continuation and explicitly compensate costs. Only fresh parent lists are constrained. We do not require the old DAG to be transitively reduced. The result strengthens the released arbitrary-appends theorem and the earlier attached proof. No priority claim.

A fresh Sol challenger independently used a private length-two route per occurrence and disjoint branches to an attached rival. Their hidden-word counterexample rules out extending the claim to inputs outside I. A second Sol reviewed the Lean types and noted that Routed.tagged continues to see all schedules. A follow-up audit confirmed that RelayRestricted fixes the domain and needs only one-sided eventual readiness. Original reviews counted at M298 and follow-up at M301, costs unknown. No changes to released materials.

The disposable CLI control verifies actual parent multisets, pairwise incomparability, distinct leaves and stored paths. Scoring uses independent breadth-first search in Python. The theorem's label priority is violated on native examples, including a tied winner reversal in the first trace. No arbitrary ID allocation, CLI internal choice, metadata equality, cache size or universal realizability is certified.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3646 from 6129c23d339641889ed1c89eee348db8f6539ee22ab244579ff6a4c36acf62f7 to 8da860d980a266441a765162d59750e9530e23116ef7a9c44e69635686bbfa37. Sync and all 1870 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The selected RelayRestricted dependency closure replayed 118 modules with 568 named theorems under warnings as errors. Axiom counts overlap, with propext 525, Classical.choice 487, Quot.sound 503 and 43 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-relayprice/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.Routed.restrictedLaw
    python3.13 -B research/lean/relay_price_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8da860d980a266441a765162d59750e9530e23116ef7a9c44e69635686bbfa37 research/lean)" vepo check

    python3.13 -B research/lean/relay_controls.py

Next recover history equivalence and tagged outcomes using only incomparable merge parents.
