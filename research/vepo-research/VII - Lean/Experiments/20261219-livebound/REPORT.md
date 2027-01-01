# Space forced by active two-edge routes

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

A label can be recycled and the obstruction still holds. Peak.Relay means the ID lies between a visible source and a main visible sink on an actual two-edge path. Peak.Limit witnesses coverage by a list of length at most m, with no assumption of distinct entries or a common choice of labels across states. Peak.Trail permits single outgoing row rewrites preserving Pure, the Round 2 lexical winner with score or absence on all visible words of length at least two including repetitions. It allows cycles and does not require a box. The previous proof that winning distances survive still applies.

For n sources, n main sinks, a lexical sink 0, at least d distinct incidences per source, 2 ≤ d ≤ n and pairwise row intersections of size at most one, Peak.bound forces m ≥ n+d(d−1)/2 between the row and column layouts. Peak.capacity gives a statewise bound of n minus the number of sources without rich relays plus the number of distinct sinks they need. Each remaining source has its own rich relay serving two or more sinks. Lost sources need relays serving just one sink. Peak.threshold forces a state with d lost sources. Peak.fromTrack converts a fixed label budget to this model under initial marked agreement, and Peak.feasible supplies a Trail with m=2n. No bound on other memory, number of edits or arbitrary simultaneous updates.

## Checks and limitations

peaks_control.py exports Lean point tables for primes 2, 3, 5, 7, 11 and 17. Independent Python checks 608 load and expansion cases, exhaustive subsets at orders 2 and 3 and structured samples above. It also tracks the actual relay set, distance-two incidence, pair answers and DAG condition over 48 and 144 individual toggles at the first two orders. Without ID 0 the endpoints disagree. Remapping helpers to high labels and adding an isolated cycle preserves the count in a separate control. No atomic rename rule is inferred. Native checks on disposable Vepo histories cover parent rank and maximal absence only. No Rust certification.

The expansion argument is related to lower bounds in [Distributed Vertex Cover Reconfiguration, Appendix B](https://arxiv.org/pdf/2109.06601#page=21). The explicit incidence system is the standard biaffine graph of [Araujo-Pardo and Leemans, Remark 2.1](https://arxiv.org/pdf/2108.06636#page=4). Here a bipartite cover constraint is derived from shortest visible routes under the Round 2 observer. Intermediate graphs can have arbitrary extra arcs and cycles. We count relay vertices used for two-step incidences under a one-row or one-edge update rule. This synthesis does not establish literature priority.

Fresh Sol challenge suggested the collision moment and a sublinear sample of lost sources. A separate Sol type review confirmed the distinction between simultaneous relay count, a fixed label budget and arbitrary rewrites. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3402 from 2ad59bbf4d3456ce892a249c84a6623e7aa5da1022bce3cf6b22837852871264 to e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2. Sync and all 849 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 722 modules, 3,294 theorems. Dependencies overlap, propext 3,111, Classical.choice 2,870, Quot.sound 2,976, 181 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-livebound/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/peaks_control.py
    CHECK_CHANGED_FILES="$(vepo ls e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2 research/lean)" vepo check

Next sharpen peak constant.
