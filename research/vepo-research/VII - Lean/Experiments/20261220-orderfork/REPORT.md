# Exhaust the possible questions

RankedWorld.model proves equality of exposed walk rows for graphs where all visible IDs point to one common hidden terminal i below the common cut B. The world label B, which is outside the old range, represents an edgeless graph. All world labels are outside the visible set. Any number of visible vertices is allowed for this upper bound.

RankedTransfer.ascend changes which hidden parent occurs. Paths ending anywhere else carry across unchanged. A visible winner on a nonempty graph remains a winner on another one whenever a favorable hidden comparison remains favorable. The edgeless world introduces no such rival. A nonvisible target below B can win in at most its own world. RankedShape.shape gives exactly the four possibilities of constant false, constant true, positive singleton, or upper cut at a visible ID as a necessary condition. The cases can overlap. It applies even to arbitrary late extensions and words. classified transfers this to stable replies.

A finite enumeration of 6048 columns on four worlds found seven of eight permitted patterns using just one arrangement of the visible branches. A crossing pattern was absent. Kernel examples checked all four edge lists. The fuller probe control below attained all eight shapes.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Scope and sources

The Algebra model has unit child-to-parent edges, zero self distance, sum over word occurrences and the least natural ID on tied scores. Picks needs an eligible word with at least two entries and an actual common winner. Foundations' distinguishing continuation is one question asking whether an old target wins. Policy neutrality concerns arbitrary permitted rankings against fresh IDs while preserving all old comparisons. Possibility's class key is now a label from a known set of distinguishable worlds, with an exact leaf output in the adaptive result. Computation's cost here counts requests including retries. Capacity, status storage, rendering effort and timing are separate. None of the observations imply a native ability to allocate particular ranks.

[Sauer, On the density of families of sets](https://www.sciencedirect.com/science/article/pii/0097316572900192) gives the classical trace bound. Our fixed-list argument is its elementary dimension-at-most-one case. [Angluin, Queries and Concept Learning §2.1](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) provides the singleton adversary. The new work for this model is the two-way correspondence with stable graph queries, including the safety construction and depth decision procedure. No priority or optimal computation-time claim. See RANKED.md.

Sol proposed the cut and depth recurrence but omitted the edgeless singleton, and a proposed direct sibling might be reachable through the other branch. We tested both issues and replaced the shortcut with independent fresh branches. A separate fresh Sol read the nineteen modules, confirmed the types and distinguished execution of can from the existential request tree, noiseless fixed cost from adaptive erasures, and list ordering from ID ordering. Both reviews charged at M343, model costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3663 from c518dec1c8973bd6fbb67c8b239db3c2597eab20d8f179f75b537bb1d6b6bb61 to 2802f8f0f217edee1b1c0f034d9d25a33975f46268cc5e2cd85e2cef4aac14ff. Sync and all 2036 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The ranked_controls.py fresh snapshot rebuilt the RankedExample closure, 416 modules and 1920 named theorems under warnings as errors. Axiom counts overlap, with propext 1821, Classical.choice 1678, Quot.sound 1750 and 99 axiom free. All five controls passed in the same isolated build. clean.log is the audit portion of controls.log. The separate library command is an alternative replay. Evidence identifies the private inventory and verification covers only this import closure. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-orderfork/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.RankedFork.contrast
    python3.13 -B research/lean/ranked_controls.py ranked_shape_control
    CHECK_CHANGED_FILES="$(vepo ls 2802f8f0f217edee1b1c0f034d9d25a33975f46268cc5e2cd85e2cef4aac14ff research/lean)" vepo check

    python3.13 -B research/lean/ranked_controls.py

Next prove a general bound from compatible splits.
