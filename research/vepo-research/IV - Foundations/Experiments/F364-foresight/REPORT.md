# Destination knowledge has zero or unbounded worst-case value

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b58182a1696557ed1a894a24eb481a0b24a110e681067d00559b980433e9bf0b. Use F363's deadline model. Let U be the minimum universal preparation price and A the maximum over destinations of the minimum price with that destination revealed first. U≥A. The choice of schedule may always depend on the destination.

**Theorem.** U=A for unit costs at every D≥2. This also holds for arbitrary nonnegative integer costs at D=2. For each D≥3, U/A is unbounded with nonuniform positive costs.

## One destination forcing many threats

With unit costs choose a maximum multiset in F363. Its path interiors are disjoint. Designate a favorite child at each interior vertex, namely the next module down its packed path. This is consistent by disjointness. Order the old tree by preorder from the sink, taking favorites first. Build the new tree as one chain following that order of modules, with the last pointing to the sink.

On a packed path whose interior has no fallback, the bottom interior vertex cannot publish in round one, since its new edge points to its old child. Each next interior vertex upward must switch strictly later by the same two-cycle. Thus the top interior switch cannot be earlier than D. But keeping its old edge during round D is impossible. Its old parent reaches it along the final chain, so installing every other pending change first would form a cycle. Consequently each packed interior needs a preparation even after the destination is revealed. Disjointness proves A≥U. At D=2 the interiors are singletons. Designate one child for every such vertex regardless of cost and the very same proof forces all of them.

## Incompatible demands

Sol clair364 independently gave this example. Let the old root module r have only child a, with m arms from a to depth D+1, root depth one. Each arm start (depth three) costs one. Other modules cost m+1. Every full arm path has its own cheap interior vertex, so U=m.

For any new tree, select the first arm start on the new path from a to the sink if present. Put it into terminal fallback in round one. Update depths D+1 down to four, one level per round, through D−2. Old edges in these early rounds cannot lead to new vertices. In round D−1 switch a and every unselected arm start. An old arm edge in a cycle would enter a. But a's own path either follows old to r, or follows new through updated deeper vertices until hitting the selected terminal, the old r or the sink. Thus no such cycle exists. In the last round switch r and the selected start. Any remaining old or temporary edge terminates. Reversing one complete arm forces some fallback, giving A=1.

## Evidence and scope

Python3.13.12 -B offline.py reproduces first.txt. Direct optimization against the favorite-child chain for 86 old-tree/deadline instances through four modules indexed with lower-numbered parents. Full-interval fallback suffices in exhaustive search because extending terminal time only removes edges. The two-arm schedule at D=3 works against all 16807 destinations, checking all within-round subsets. 316388 units with replay. Inference unknown. The [strong loop freedom](https://schmiste.github.io/podc15.pdf) model supplies the robustness constraint. The quantifier comparison and packing-based adversarial destination concern optional temporary versions. Worst-case equality does not preclude average savings. Next distinguish information content from the cost of locating that information.
