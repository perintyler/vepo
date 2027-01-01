# Exact balanced capacity on cyclic Vepo dependency graphs

On a real 76-switch source family, 1,333,624,632,352 distinct selections meet a 90 percent score floor, retain exactly half frequency on every varying switch and satisfy the specified lexical and relative parser checks. No larger balanced family is possible. On a different 1,390-hunk family the maximum has 331 decimal digits at the 90 percent floor. The addressable size is a property of the synthesized set. Computational evidence for the method is in graph, profile and polynomial work, without global enumeration.

## Contract and results

Use 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf, lexical hunk rules from obligations11, and 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99, grouped edits from relative17. The latter requires clean native parser receipts on 34 changed paths with clean endpoints. Seven more paths are out of scope in relative, held byte-identical to old in frozen. Each score is net nonblank growth, with floor rounded up against the best point. No judgment about code utility, build success or semantic correctness. Count distinct masks uniformly, with every variable fixed or exactly half on.

|Family|Floor percent|Floor|Controls|Optimum or log₂ of optimum|Whole bits|
|---|---:|---:|---:|---:|---:|
|Hunks|90|36284|1100|log₂ 1097.909862|1097|
|Hunks|75|30237|1136|log₂ 1135.946886|1135|
|Hunks|99|39912|747|log₂ 743.954659|743|
|Relative|90|13545|41|1,333,624,632,352|40|
|Relative|75|11287|46|56,425,888,020,728|45|
|Relative|99|14899|25|17,661,176|24|
|Frozen|90|7619|32|1,829,508,560|30|
|Frozen|75|6349|36|53,671,888,192|35|
|Frozen|99|8381|19|258,752|17|

Exact integer results and endpoints in final.json plus extra.json. All three frozen optima match the independent forest algorithm. The new hunk and relative 90 percent optima improve the previous highest-mean-at-ceiling counts by factors 1.5801 and 1.6569. Only the latter gains a whole address bit. The respective maximum independent hard-floor menus gave 1022, 36 and 28 bits. These are different controls. The new decoder coordinates edits to maintain the score and fair marginal frequencies.

## Method

By joint31 every fair family is contained in a legal cube from a monotone labeling 0,*,1 on the implication SCCs. Neighboring varying components have to agree under implications since equal means and monotonicity imply pointwise equality. The controls are the connected components of the varying vertices on the undirected cover graph. For each labeling, by balance29 keeping exactly the assignments whose score and complementary score both clear the floor G is uniquely optimal. Fixing an off pin also fixes its implication predecessors. The previous reachability check verifies that all additional ternaries are redundant.

Eliminate SCCs with fill, using original cover edges to connect and constrain. At a separator keep exact statuses, partition of open varying vertices connected via processed paths, signed gain a per open part, number k of sealed controls, closed best score s, and sorted closed losses w. Singleton boundary vertices with no processed incidence may be implicit. Join equal boundary assignments by unioning connected blocks, adding signed gains on merged parts and merging loss lists. Each vertex contributes once at its own bucket. Losing the last representative of an open block adds max(0,a) to s and |a| to w. Fill ensures the remaining separator suffices to determine the future. This generalizes spectrum32 from one to multiple open parts.

For identical boundary and k discard B when

    s_A−s_B ≥ Σ_i max(0,w_Ai−w_Bi) + Σ_j max(0,a_Bj−a_Aj).

Use identical loss bits and identical physical orientations on open parts. The displayed right side bounds the worst deficit, including when future mergers restrict the open bits. Pairing commutes with complement so every passing pair still passes. Sol separator_review checked the argument, ties and closure. Isolated SCCs can be set aside. Fix all at preferred settings except for the j smallest absolute gains, for each admissible j. This dominates any other j by direct sorted coupling. Reintroduce them before the final dominance comparison. Each spectrum then needs a central subset-sum interval count, evaluated by packed shift-add or grouped logarithmic derivative recurrence as in balance29.

## Pruning from a known family

The unrestricted hunk tables exceeded the cumulative weight guard twice. For an existing family of N points set K=N.bit_length(). To improve, a label must have k≥K and doubled mean M≥2G. For any integer λ≥0, let D=max(M+λk)−(2G+λK) from the full joint31 mean curve. Minimize D by discrete convex search over λ. At any separator compare records with identical boundary statuses and connectivity, even across different numbers of sealed controls. Discard one whose partial value

    2s + Σ a − Σ w + λ times sealed count

falls more than D below another. Indeed every extension adds identical remaining contributions and component increments to the two partial values. An improving extension of the discarded record would therefore yield a legal extension exceeding the global maximum with the replacement. This argument needs only the potential upper bound and a feasible incumbent. It is distinct from the count-preserving orientation coupling. Compare [cost-based filtering](https://www.dcs.gla.ac.uk/~pat/cpM/jchoco/knapsack/papers/focacci99.pdf). If K already equals maximum dimension, retain only maximal sealed count at each boundary by the same replacement proof.

## Costs and checks

The 90 percent hunk case has 843 isolated SCCs. λ=101, D=372. The graph pass used 41,556 profile joins, 32,561 insertions and 2,990,511 charged comparison slots. The strongest partial key retained up to eleven simultaneous laws. Twenty-nine final core profiles. First polynomial trial exceeded its work cap. After restoring isolates and applying dominance again only four distributions needed counting at dimensions 1098 through 1101. They used 1,122,747 grouped recurrence slots. The 75 percent pass hit the 30M comparison-slot guard. The maximum dimension itself supplies over 2^1135 choices, so only that dimension can win. Width-only filtering used 5,393 joins and one final distribution. The unrestricted relative run needed 49,549 joins and at most five simultaneous profiles per key. Both predictions passed. Additional costs include topology and the prior mean and incumbent calculations, with frozen controls reused. Counts are mixed units. No timing or extrapolation to arbitrary graphs.

One interior address per optimum checked by inversion and complementary rank reversal, every polynomial coefficient checked by ordinary subset update. Exactly nine direct lexical rescans passed. The earlier per-file language count proves byte injectivity on each enclosing raw hunk box. In the grouped cases all allowed file projections in each enclosing coordinated cube were tested for injectivity and applicable native labels from fixture da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde. The subset counts are therefore attained by distinct byte maps. No new parser runs. Seed 3501, 100 systems, 100,772 ternary vectors and 44,303 endpoint-subcube probes. Mean and count oracles agreed, including 36 maximum-only tests. Worst-case profile growth remains exponential even at width one by spectrum32.

Private Delta 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, Python 3.13.12. Evidence manifest 2cf673816eb211c7bf2604e6eab4c7e0b1779d6af66bc11f4b2ca44787356607. From the Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/cyclic35/replay.sh" with adjacent frozen studies and optional search14 and obligations11 source caches. Constituent commands executed separately, script syntax checked. Unknown inference costs.

Next integrate a standalone optimizer with no private incumbent dependency, direct ranking and explicit refusal on exhausted resources.
