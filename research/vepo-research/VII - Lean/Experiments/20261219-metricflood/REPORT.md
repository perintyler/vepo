# Decide the least number of cells that must change together

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Width.verified characterizes every some m returned by solve localQuery as exactly the least budget permitting a Road. Width.failure specializes to none iff some endpoint violates Metric or the two fail Edits.Same. These encode faithful realization with arbitrary auxiliary IDs and Round 2 future substitution by winner, cost and absence on all repeated input words. The algorithm tests metric validity, clips detours at the larger endpoint maximum plus one, filters the per-column pools by metric and observer, floods for bounded Hamming adjacency and searches thresholds from zero to the number of distinct sources. Product decomposition lifts the results and a whole-column change always gives that upper bound for equivalent valid endpoints.

Width.dagInvariant propagates visible antisymmetry, so the individual realizations can be DAGs if this condition holds initially. This provides neither a single-edge graph schedule nor a shortest table path. Sol challenged capping, termination and DAG scope. Separate type review confirmed the quantified result and those limits.

Compare [Colcombet and Daviaud](https://openaccess.city.ac.uk/id/eprint/21296/1/version_journal_v3.pdf) on additive distance automata, [Mouawad et al.](https://arxiv.org/pdf/1404.3801) on reconfiguration, [Dijkstra](https://www.cs.cornell.edu/courses/JavaAndDS/shortestPath/1959dijkstra.pdf) on finite graph paths and [Chen and Tan](https://arxiv.org/pdf/2410.19246) on directed distances. This synthesis concerns the lexical minimizer and its summed cost over all repeated words, partial directed distances with auxiliary vertices and a bottleneck on changed cells. No novelty or performance claim.

## Bounded checks

Shared metricsearch_control.py compares 22 Lean solver answers with independent bounded column search across 1506 profiles. It samples probes of lengths two through nine. Cases include empty and repeated sources, a presence change in a two-source cycle, the clipping tie, invalid diagonal, a moving marked pair (3,3) to (2,4) at width two and sixteen cycle price combinations. The disposable native control covers parent relationships, rank and maximal absence. The synthetic distance searches do not certify Rust. All reviewer costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3374 from 0f17ff5dced546102ac2fe1b00e7c5d3795db6ab3d0762b3747ab5420be1edcc to ec89f0416af815d41cc52aa7c1c3073a8a3fcdddaac4db8a96bd8e49b689de87. Sync and all 775 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 655 modules, 3,046 theorems. Dependencies overlap, propext 2881, Classical.choice 2651, Quot.sound 2753, 163 axiom-free. Metricproduct and metricflood share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-metricflood/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/metricsearch_control.py
    CHECK_CHANGED_FILES="$(vepo ls ec89f0416af815d41cc52aa7c1c3073a8a3fcdddaac4db8a96bd8e49b689de87 research/lean)" vepo check

Next fix the ID universe.
