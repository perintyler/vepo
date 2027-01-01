# Linear temporary space is sometimes necessary

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Incidence.Plane.family gives arbitrarily large pairs of DAGs boxed below M = 3n+1. One can transform one into the other by single-edge edits preserving the full history observer and acyclicity with n extra labels. Even with arbitrary intermediate cycles and the power to rewrite an entire outgoing row at once, any Track needs at least M/8 extra labels. Together with Linear.linear this settles worst-case order along unbounded sizes. Neither a best constant nor a lower bound at every size is asserted.

Incidence.Form uses visible IDs for n sources, n main sinks and a lexical sink 0. Sources reach 0 directly. For the other source-sink pairs the prescribed relation R means distance two, with absence elsewhere. The start graph routes through one relay per source. The finish graph uses one per sink. The common sink at ID 0 protects source-only comparisons from newly shared helpers. Visible sink occurrences force their own target whenever there is an answer. Thus Pure, the Round 2 winner with total score or absence for every visible word of length at least two including repetitions, agrees. The earlier extension theorem lifts this agreement. Incidence.feasible uses an extra bank of n relays to transfer to the column layout, then returns to the original label range.

Incidence.barrier applies for any pattern with at least d distinct neighbors per source, 2 ≤ d ≤ n, and at most one common neighbor per pair of sources. Preserved exposed distances force a hidden relay on each incidence. A rich relay reaching two or more sinks can serve only one source. A row rewrite changes the number of sources lacking rich relays by at most one. At exactly d such sources, the remaining sources need n−d relays. The d lost sources need at least d(d+1)/2 more, since each of their distinct neighboring sinks needs a separate relay. Hence d(d−1) ≤ 2k with k extra IDs. Plane.need specializes to n=p² and d=p via the lines y=mx+b modulo a prime p, using modular cancellation and unbounded primes in Std proofs.

The expansion argument is related to lower bounds in [Distributed Vertex Cover Reconfiguration, Appendix B](https://arxiv.org/pdf/2109.06601#page=21). The explicit incidence system is the standard biaffine graph of [Araujo-Pardo and Leemans, Remark 2.1](https://arxiv.org/pdf/2108.06636#page=4). Here a bipartite cover constraint is derived from shortest visible routes under the Round 2 observer. Intermediate graphs can have arbitrary extra arcs and cycles. We count relay vertices used for two-step incidences under a one-row or one-edge update rule. This synthesis does not establish literature priority.

Sol independently suggested the private-relay count and an n spare transfer, and checked the lexical sink issue. Stopped that assignment after its interim evidence. A separate Sol read the types and confirmed the label interpretation and general intermediate states. Costs unknown.

## Finite controls

incidence_control.py compares Lean-exported points to independent modular incidence at orders 2, 3, 5, 7. Order four violates the common-neighbor condition. Checks exhaust d-subsets at 2 and 3 and sample larger orders. At 2 and 3 independent edits replay 48 and 144 moves with pair probes and DAG checks. Removing sink 0 can change the answer between endpoints. Disposable native Vepo checks cover parent rank and maximal absence only. There is no implementation certification of the rewrite model.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3396 from c1e403107504eb3bf8673130f58b85f7963a1bb4de67637fdfa1ffb3013482e9 to 2ad59bbf4d3456ce892a249c84a6623e7aa5da1022bce3cf6b22837852871264. Sync and all 840 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 714 modules, 3,268 theorems. Dependencies overlap, propext 3,086, Classical.choice 2,845, Quot.sound 2,951, 180 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linearlower/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/incidence_control.py
    CHECK_CHANGED_FILES="$(vepo ls 2ad59bbf4d3456ce892a249c84a6623e7aa5da1022bce3cf6b22837852871264 research/lean)" vepo check

Next measure simultaneous relay use.
