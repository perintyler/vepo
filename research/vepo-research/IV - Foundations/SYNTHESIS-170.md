# When can a software dependency absorb more parallel effort?

[Prior checkpoint](SYNTHESIS-159.md) considered discovering which dependencies exist. Here dependencies are known, but their transition functions are accessible only by evaluating them. A stage consumes predecessor states and returns a state. Ask for every realized result. Between consecutive waves workers can share all answers. Prices measure total requests by a deterministic protocol with worst-case correctness. The protocol cannot use extra information about specific implementations.

## A topology test for fixed schedules

A fixed schedule assigns each stage one wave and queries its table on every input then possible. The benchmark maximizes the total over a single collection of tables. Prices may differ by stage unless stated.

| Dependency structure | Fixed schedule compared with fully adaptive probing |
|---|---|
| Line, arbitrary widths | Exact for all deadlines. At a stage, pay the minimum input width back to just after the most recent stage in the same or later wave. |
| Tree, outputs used at most once, common width | Exact for all deadlines. Pay the product of widths of branches still unresolved. Marginal savings decrease with each extra wave. |
| Tree, one input per node with shared outputs | Exact up to two waves. A three-wave example costs 12 adaptively versus 13 fixed. |
| DAG with joins, two waves | Exact through three layers. At four layers partial information can help. Even binary functions with unit prices admit a separation. |

[Line proofs](Experiments/F162-flows/REPORT.md) repair an exposed path without reducing the image rank of any interval. The [formula proof](Experiments/F170-formula/REPORT.md) prescribes the last answer of a closing subtree independently, using the absence of shared consumers. On a perfect d-ary formula with n vertices and height h edges, common width m and unit prices, the optimum with R waves exceeds n by (m^d−1) times the number of vertices within h−R edges of the top. For a balanced binary tree with 15 vertices and binary state, the exact prices are 36, 24, 18 and 15.

At a [fork](Experiments/F163-forks/REPORT.md), giving siblings different guesses guarantees that some can advance before the common value is revealed. A family saves almost one quarter. For uniform width the best fixed schedule costs at most e times optimum. The [proof](Experiments/F164-hedge/REPORT.md) chooses a common random threshold for how much prior work counts as extensive tabulation. Its charge bound has a matching dual but the actual maximum ratio remains open.

## Why marginal maxima fail

The number of possible argument tuples at a join is controlled by a vertex cut from still unresolved stages. [Simultaneous attainability](Experiments/F166-joins/REPORT.md) follows over sufficiently large finite fields by selecting a common linear realization. Binary interfaces can force incompatible maxima. With two latent bits, binary relays, and an edge job per relay pair in a graph, the maximum joint price is twice the total edge weight plus twice the maximum three-cut weight. Repeating independent blocks with joint receivers makes the ratio of separate to joint maxima unbounded. Computing the exact two-wave optimum is NP-hard.

[Partial entries](Experiments/F167-slices/REPORT.md) can force overlap of possible inputs to a later stage. With [two-input stages](Experiments/F168-arity/REPORT.md), partial probes can instead make different terminal jobs demand incompatible worst replies. [Uniform prices](Experiments/F169-unit/REPORT.md) still separate, 118 versus 119 on 58 vertices. Two binary trees replace high prices by the proven cost of making a result available before the second wave.

## Implementation and verification

[ROUTES.md](Experiments/F165-routes/ROUTES.md) and [the working planner](Experiments/F165-routes/routes.py) cover lines and trees with shared outputs and one input per stage. Saved revision 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737. The native case inspected eight potential file targets in two batches and matched the five serial state results. The planner checks fixed upper cost before reading files. It does not implement the general DAG optimizer or the hedging policy. There is no performance benchmark.

[Audit](verify-through170.py) and [log](verify-through170.log) checked 163 continuation freezes, 377 ledger entries, 17 seals, 16 verified releases, 113 immutable paths and 16 recent offline replays. Direct Python suite passed 165 tests. Vepo syntax passed on 76 paths. Configured check selected formatting only and retained its dependency mismatch warning.

Next decide whether an increasing output width at a join can destroy the formula theorem even without shared consumers. Another test is the value of exposing a compact description instead of an opaque state transition.
