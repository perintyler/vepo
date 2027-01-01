# Graph-only separation and replay

LayerReplay.compile uses the generated upper book only. None is equivalent to failure of edge inclusion. Some none is equivalent to inclusion plus full endpoint substitution. A returned parent packet accepts on the upper graph and rejects on the lower and all further deletions. Every verify call computes the augmented tables and returns a Boolean inside some. closed makes no verdict claim for unrelated inputs.

Seven executable cases give three equivalences, three packets and one rejection. Each packet was replayed on both bounds and the empty graph. Tests cover a cycle, empty inputs, hidden changes, loss of a shortcut at the same winner and loss of a mixed candidate. The threshold search can still be expensive.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and review

Round 2 Algebra's fixed interface is visible ids. Each child-to-parent edge costs one. The old graph generalization admits cycles and duplicates with a zero-length self walk at every ID. expose reads these walks on visible sources. Pure compares the minimum total then natural ID with repetition and absence, for words of length at least two. Ordered maxima retain first occurrences. Substitutable uses separated continuations with raw and reduced answers. Foundations' distinguishing probes can now run directly from these lists, Possibility's reference recognition tests need no advance labels, and Computation's sharing reasoning can use the generated verdict, subject to acquisition, failure and size conditions. This is no measurement of traversal, cache or implementation performance.

[Isabelle AFP, Refine Monadic, Breadth First Search §3.1](https://isa-afp.org/browser_info/current/AFP/Refine_Monadic/outline.pdf#page=129) formalizes shortest distances and predecessor and intermediate-layer results. The traversal and shortest-prefix argument are established methods. We add the fixed-support extremal construction and specialize executable lists to the history and packet pipeline. No general novelty claim.

Sol independently identified the same refined two-set bound and the single-layer stopping pitfalls. A separate Sol inspected the nine module types, highlighting the uniform support domain, membership semantics and distinct diagnostic and replay outcomes. Both assignments recorded at M328 with costs unknown. Private LayerBound and existing saved LAYERS.md and layer_controls.py were protected by preflight. We used LayerRadius, namespace WalkLayers, WALK_LAYERS.md and walk_layer_controls.py. No overwritten files. The finite evaluation driver needed explicit types on the indexed edge filter. Extraction completeness, lexical order, transaction consistency and Rust execution remain external.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3657 from 579968681a60bb1ba89f14621ed87868770a42775fe42d96a760bb28a3ad3c94 to 664039459861799587ec81ea2794b87945ed7d6c081eadf91ef9776e8f768a53. Sync and all 1970 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The LayerReplay closure rebuilt 176 modules with 778 named theorems under warnings as errors. Axiom counts overlap, with propext 721, Classical.choice 672, Quot.sound 696 and 57 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-walkemit/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.WalkLayers.closed
    python3.13 -B research/lean/walk_layer_controls.py layer_replay_control
    CHECK_CHANGED_FILES="$(vepo ls 664039459861799587ec81ea2794b87945ed7d6c081eadf91ef9776e8f768a53 research/lean)" vepo check

    python3.13 -B research/lean/walk_layer_controls.py

Next replay the traversal on disposable merge data.
