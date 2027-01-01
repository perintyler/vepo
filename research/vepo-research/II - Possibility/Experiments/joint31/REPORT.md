# Fair coordinated edit families via graph separators

At least **2^1097 distinct** lexical source maps on one real Vepo revision pair can be directly addressed while attaining the same 90 percent score floor as balance29. The corresponding syntax-relative and frozen-old cases give 39 and 30 whole bits. Upper bounds for arbitrary uniform balanced choices on these three inputs are respectively 1101, 42 and 32. These are exact mean-based ceilings. The optimal entropy below them is unresolved.

## Why arbitrary subsets reduce to intervals

Take any nonempty set of satisfying Boolean edit masks, uniform, each coordinate fixed or exactly half on. Edges are implications x≤y with some pins, plus only clauses proved redundant by reachability. Label a vertex 0, *, 1 for fixed off, varying and fixed on. These labels are monotone in that order. Two adjacent varying bits agree everywhere because their difference has one sign and zero mean. Contract SCCs and propagate fixed-off pins downwards. Any path between two varying vertices has only varying intermediates. Thus the connected components of the varying subgraph of the **undirected cover graph** suffice for enforcing all such equalities.

Conversely any monotone labeling gives a legal Boolean cube on those components. Different components need no relation, and every original set with this labeling is contained in the cube. Give each component the sum of its gains. By balance29, at threshold T the unique largest balanced subset with this labeling, when nonempty, keeps exactly scores between T and 2M−T for center M. If two cubes tie on center, their valid counts can still differ. Sol joint_fair supplied gains (2,2) versus (3,1) at T=2, two versus zero points. Signed gains x−y at x≤y and T=0 separate coordination from independent SCC toggles already on two variables.

## Computing the envelope

Compute maximum doubled center for each possible component count by eliminating SCC vertices in min-fill order, turning remaining neighbors into a clique. A bucket retains assignments 0,*,1 of remaining neighbors, connectivity partitions of their varying vertices through processed parts, and count of components completely forgotten. Use each original cover edge when its first endpoint is processed. It tests monotonicity and merges its ends when both vary. Fill edges carry no constraints. Join child partitions by taking the equivalence closure of their union. Add the forgotten vertex's contribution once (zero, aggregate gain, twice aggregate gain) and count a completed component exactly when its last representative is removed. Keep the highest contribution, then least high and low original masks, via packed integer scores.

The remaining bag separates all processed vertices below it from future edges, since child neighbors form a clique when the child is eliminated. Thus future merges and gains depend only on this record. Induction gives the optimum at each count. Independent roots combine by runs28 max-plus convolution. Fixing one whole control favorably decreases the count by one and weakly improves mean, so full profiles have no holes and are nonincreasing. At bag size b there are at most 3^b Bell(b) boundary types and n+1 count values. Pairing tables is polynomial in n for fixed b. The prototype uses full partitions. Compare [Bodlaender et al. on connectivity DP and representative sets](https://arxiv.org/abs/1211.1505). No rank compression theorem assumed for this objective.

## Observations

|Policy|SCCs after pins|Cover edges|Order width|Boundary records emitted|Join pairs|Root sums|
|---|---:|---:|---:|---:|---:|---:|
|Hunks|1250|408|2|8933|472420|11187|
|Relative|68|64|5|9794|54560|169|
|Frozen|42|20|1|233|902|152|

These widths are achieved upper bounds. Charged graph work 2,911,869, 13,545 and 4,197 steps respectively includes a quadratic SCC pair scan. Source mining and native syntax receipts inherited from obligations11 and relative17. This graph arises from a restricted lexical test and a particular syntax policy. General software dependencies may have high width. The complete two-layer 15 by 15 control hit the bag cap as intended.

|90% floor|Raw mean bound|SCC only|Coordinated|Selected log₂|Whole bits|Witness|
|---|---:|---:|---:|---:|---:|---:|
|36284|1098|1101|1101|1097.250|1097|36301|
|13545|39|42|42|39.550|39|13608|
|7619|31|32|32|30.769|30|7706|

Both predictions passed. The strong SCC-only baseline actually matches **every** coordinated mean on the first two instances. Frozen shows only two strict mean improvements over its full profile, with equal bounds at all three tested percentages. Full 75 and 99 percent ceilings in real.txt. Most of the gain comes from simple equivalences. Independent hard-floor boxes from runs28 allow 1022, 36 and 28 switches respectively. The larger encoded families offer balanced marginals without arbitrary independent toggles on every edit.

Checked every retained global endpoint pair for legality, score and component count, then tested exact rank inversion and complement reversal at one interior address per 90 percent family. All coefficients matched ordinary subset DP. Three direct lexical compositions passed. For hunks the record-language image count is injective even across the enclosing raw interval before imposing ties. In the grouped cases all 108 and 94 covered local projections respectively were checked for per-path injectivity and applicable syntax labels, with seven old images fixed under frozen. Since different component choices differ in some path's local mask, distinct byte maps follow even across correlated files. No new parser runs or claims about builds, type checking, utility of code growth or runtime.

## Reproduction

Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf and 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99. Previous syntax fixture da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde. Private Delta 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, unchanged Slot. Python 3.13.12, seed 3101, 100 systems and 114,596 ternary assignments cross-checked including exact tie breaks. Costs of inference unknown. Evidence manifest 3087d7f0ed8234c272c4a21b37a95acb2502c4dc0d5eac56efa6aad6b7c5bd7d.

From the assigned Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/joint31/replay.sh" with adjacent frozen studies and optional verified search14 and obligations11 source caches. Components executed separately, shell syntax checked. Next close the gap to the true entropy optimum. How much can a different weight distribution recover at the same or lower dimension?
