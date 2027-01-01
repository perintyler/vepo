# Exact value of a temporary independent implementation

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 3ad281194202ef29975bc1b7c4aa8411d9ba64cc3dd2a347060ee9b21ca70678.

Each of n≥1 modules must switch from an old to a new local version. Each version delegates to a module or terminates at the sink. Both complete deployments terminate. Each switch is direct or via a temporary implementation terminating independently, installed in one round and retired later. Every partial subset of changes in each round must work. This is [strong loop freedom](https://eprints.cs.univie.ac.at/5442/1/04_loop-free.pdf) with the additional option of capacity-limited temporary versions. Functional equivalence of those versions is assumed.

**Theorem.** With unlimited workers the worst optimal round count is

    T = 1 + ceil((n−1)/(k+1))

for either at most k fallback installations in total or at most k simultaneously active fallbacks, including intermediate subsets. With P workers it is Θ(T + ceil(n/P)). Rotation cannot improve the worst case. The theorem optimizes the worst endpoints, and is not an instance-specific claim.

## Necessity by time accounting

Reverse a path. Old i delegates to i−1 and new i to i+1, with both out-of-range ends terminating. Write a_i for leaving old and b_i for entering new. For each adjacent pair, b_i must strictly exceed a_(i+1), since otherwise a partial publication can create the two-cycle. In H rounds sum these inequalities to obtain

    n−1 ≤ a_1 − b_n + Σ_i (b_i − a_i) ≤ (k+1)(H−1).

The sum counts fallback occupancy at round boundaries. This sharp argument came from Sol cuts362. Mandatory publications also cost n worker operations.

## Sufficiency by depth classes

The n=1 case is immediate. Root the new dependency tree at the sink, with depth one for direct terminal modules. Consider only nonleaf modules at depth at least two. There are at most n−2, since either there are none or a depth-one vertex and a leaf are excluded. Group them by depth modulo T−1. The smallest class has at most floor((n−2)/(T−1))≤k members. Give exactly these vertices temporary implementations in round one, retiring them in round T.

Every other vertex switches directly one round after its new parent leaves old, counting the sink at time zero. Between selected internal vertices on a branch there are T−2 unselected vertices. Before the first selected one there are at most T−1. After the last selected one there are at most T−1, allowing a leaf at the next matching depth. A branch with none selected has depth at most T. Thus each vertex enters new after its new parent left old, and all finish by T. At every partial publication a new edge leads only into the new forest or a terminal fallback. Old-only cycles are also impossible. This proves robustness. Split each round as needed into groups of P. At most 2n changes suffice so this costs ≤T+2n/P rounds.

## Evidence and limits

Python3.13.12 -B offline.py reproduces first.txt. All 18247 final rooted trees for n=2..6 with fixed sink and all capacities below n passed the sufficient timing inequalities, independently of the initial tree. Explicit monotone state search with rotating capacity and every within-round subset on reversals through five attained exactly T. 1115674 units including replay. Inference unknown. No native fallback mechanism is assumed. Next price heterogeneous fallback availability and construction, or ask which observables predict the value of preparing a fallback before the target is known.
