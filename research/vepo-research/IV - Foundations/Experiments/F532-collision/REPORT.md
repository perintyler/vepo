# Two rounds are powerful but insufficient for a shared dependency check

Saved 6eefac09514e9cb968959b1a07c4f619721d382a69c93b0c411ff794a1ee0e42, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0e64421cf40834a8c9bd5a41525d0e2929a5349a257294c146387f13addd4d4a.

F531, but allow a shared decision procedure. Query a site for the bit indicating whether it changed from baseline. On arbitrary assignments decide if any hazard edge has both endpoints changed. A yes means the reuse promise is unavailable. D is optimal deterministic worst-case query count and D₂ restricts to two committed batches. For any graph with an edge,

    D ≤ D₂ ≤ 2D−1.

A graph on six sites already has D=5 and D₂=6. This is a node-query problem as in [Graph properties in node-query setting](https://arxiv.org/pdf/1510.08267), with an additional commitment deadline. The measure counts distinct site inspections on an immutable state, excluding planning and declaration validation.

## Proof

Use the query set on the all-zero path of an optimal strategy as the first batch. It covers every edge. If its marked subset is independent the remaining task is an OR on all outside neighbors of those marks. On the input marking exactly that subset, all those outside neighbors must be inspected by every correct strategy. The original strategy must also inspect its root which is in the first batch. Sol independently gave this sharpening.

To compute D exactly let S be the residual graph's vertex set. For edgeless S cost zero. Otherwise minimize over i in S the quantity

    1 + max(D(S−i), |N_S(i)| + D(S−i−N_S(i))).

For a positive answer, every remaining neighbor must be zero and all other edges incident to those neighbors can then be dropped. To justify additivity take the subproblem's hardest negative input after fixing those neighbors to zero. Inductively each subproblem has a negative input forcing its stated cost against each given correct decision tree. Thus no interleaving beats this recurrence.

For D₂ enumerate first batches and all independent positive subsets. The outside neighbors of any observed marks are mandatory. Remove those and first-batch sites. Every nonisolated vertex of the residual graph is relevant, because setting its neighbor alone positive and varying this vertex changes the answer. As all last questions are committed together this gives the exact cost. First-batch conflicts need no further queries.

Python3.13.12 -B offline.py reproduces first.txt. Presummed 310288 orbit and subset units per pass, 620576 with replay. All 156 unlabeled six-vertex graphs give just one strict gap up to isomorphism. Its complement is the path 0,2,4,5,3,1. Padding with isolated sites preserves costs, so this is minimal by site count. Empty graph costs zero. Sol separately found a bipartite example with nested neighborhoods, which invites a length-dependent test. Inference unknown. Next seek an exact many-round law on the latter family.
