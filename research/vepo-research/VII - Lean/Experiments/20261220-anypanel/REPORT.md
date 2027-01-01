# Sharp fixed test count

At insertion find any previous graph sharing the old key. If there is none, all old classes already differ from the new one. Otherwise compare with this single representative. All matching old graphs are mutually equivalent, and every eligible threshold is constant on each old class. Add one test only on disagreement. PanelSelect.history proves exact agreement with full substitution in the listed population. replay verifies the same bits on separately augmented graphs.

PanelCount.count bounds tests by the size of any list of covering codes whose collisions imply equivalence, minus one with natural subtraction. bound uses distinct selected keys, hence the class count. On the empty graph plus n variants with edges 0→c and 1→c for distinct c from 2 onward, every admissible test missing label c gives the same answer on that variant and the empty graph (PanelFork.cannot). The mixed word selects c only there. Hence n tests are necessary and attained (PanelSharp.lower and tight). This concerns fixed lists of threshold tests.

Controls covered empty input, six family sizes, order reversal, duplicate populations and an out-of-population collision. A fork to 9 shares the empty signature on the panel trained with only one fork to 2.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Contract and related work

Round 2 Algebra becomes expose over a common visible ids and unit child-to-parent walks with zero self even on isolated vertices. Scores count repeated occurrences, with the smallest natural ID breaking ties. Pure compares every visible word of arity at least two including absence. Substitutable adds legal separated futures, including ordered maxima and reduced answers. Foundations' distinguishing continuations are rendered as stable old-target tests. Possibility's exact key is a finite vector over a listed population for the history observer. Computation's transfer uses explicit cache weights and cold traces with failures. The finite list may include repeated, cyclic or incomparable graphs. It is trusted to cover the inputs being compared.

[De Bontridder et al., Branch-and-bound algorithms for the test cover problem](https://users.dimi.uniud.it/~giuseppe.lancia/psdir/TestCover.pdf#page=1) formulate pair separation by binary attributes. The present contribution instantiates separation with an executable graph witness, insertion proof, packet realization, sharp graph family and failure conditions. We make no minimum-size claim per instance or general novelty claim. See PANELS.md.

A fresh Sol challenger independently derived the partition bound. Its proposed self-loop lower example fails because length-zero self paths already answer repeated constant words. We instead use disjoint mixed-word target labels. An independent Sol inspected all ten modules and confirmed population, count, readiness and storage limits. Reviews charged once at M333, costs unknown. The guide example initially needed an explicit test binder type in Lean. See anynative/first.log and examples.log. Native acquisition and rank mapping remain outside Lean.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3658 from 664039459861799587ec81ea2794b87945ed7d6c081eadf91ef9776e8f768a53 to 4ec94ba4ba433bd31ef350f49e1b57b152bb346e1d013ca35ce1269fbba45fc8. Sync and all 1987 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The PanelReuse closure rebuilt 186 modules with 815 named theorems under warnings as errors. Axiom counts overlap, with propext 756, Classical.choice 706, Quot.sound 731 and 59 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-anypanel/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.Panel.reuse
    python3.13 -B research/lean/panel_controls.py panel_count_control
    CHECK_CHANGED_FILES="$(vepo ls 4ec94ba4ba433bd31ef350f49e1b57b152bb346e1d013ca35ce1269fbba45fc8 research/lean)" vepo check

    python3.13 -B research/lean/panel_controls.py

Next include failures and sharing across the population.
