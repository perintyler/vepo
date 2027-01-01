# Most efficient file budgets disappear under linear pricing

Across eighteen synthetic 16-service histories on nine Vepo triples we found 312 Pareto points counted separately by history. **227 cannot optimize the sum of overlay bytes and a nonnegative scalar price per switched file**, even allowing ties. The hard-budget optimum is the smallest overlay bill attainable with at most the given count. Compare the best plan inside that budget among all plans supported by any scalar price, and a second exact budget solver confined to the static menu of overlay218.

|History|Efficient|Supported|Worst loss supported|Worst loss static menu|
|---|---:|---:|---:|---:|
|604 single|9|2|287900|306664|
|604 cycle|169|9|185826|232015|
|513 single|8|2|127654|131499|
|513 cycle|42|16|385903|1261340|
|144 cycle|13|13|0|84664|
|168 single|4|3|18243|53676|
|168 cycle|23|9|28000|107352|
|192 cycle|26|13|19553|28172|
|240 cycle|9|9|0|0|

The nine omitted histories each have one point. Losses are raw target overlay bytes, with maxima taken separately. At 513 cycle with 214 changes allowed, the optimum uses 5675095 bytes against 6060998 best supported and 5853910 best static menu. At budget 16 the first two agree at 6475174 and the menu costs 7736514. Free service lower bounds and better fixed endpoints are in main.log. These are model results on recursive spelling queries and reconstructed historical data, with no runtime measurements or behavioral guarantees.

## Algorithm and verification

Following the [multiobjective network approach](https://arxiv.org/abs/1802.08637), keep the best gain over the all-old reference at each change count, discarding dominated pairs. Here the decomposition comes from the implication order and time boundaries. Sign pinning improves both criteria simultaneously. Combine disconnected components by pairwise addition. For a component whose root is required by all, a root-off service forces the entire component empty. In any interval with exterior zero states where neighbors exist, split on an initial off service or the end k of the first maximal root-on run. Within that run add root rewards and root switches on each boundary with an actual neighbor. Solve remaining induced components independently on the same interval, with exterior zero and free global endpoints. If k precedes the interval end, the next service is off and recursion resumes after it. Every schedule has such a split, all resulting choices are legal, and each changed coordinate is charged once per actual boundary. The same exterior states make dominated pairs safely replaceable. Small residues lacking a root use explicit ideal DP with fixed exterior zeros. Dissimilar endpoint states in that DP keep separate frontiers until boundary costs are paid.

For T services, d blocks, f physical files, local frontiers have at most 1+(T−1)f entries. Root recursion has O(dT²) interval states and O(dT³) split choices before frontier products. Residual ideal enumeration remains exponential and refuses above 12 blocks or 64 legal states. 604 cycle required 4776 cached states, 11010 retained pairs and 185519 pair additions. 513 cycle required 64 residual mask probes, 1949046 residual DP transitions and 86882 pair additions. Compare 4290 restricted-menu transitions and 3303228 full residual visits for the scalar checks there. No inference about relative wall time.

Compute the upper concave hull in gain versus switch space keeping collinear points. Every consecutive rational slope and both extremes agreed with independent full temporal closure cuts after exact integer scaling. This checks support. Completeness away from the hull relies on the decomposition proof. Every retained final witness for both methods agreed with direct rescoring and prerequisite checks. On 98 small cases compared with complete ideal DP and checked support by the independent feasible slope interval criterion. Sol's single file with gains 2,−3,2 gives gains 1,2,4 at counts 0,1,2. The middle requires a price at most 1 and at least 2. See REVIEW.md for the two-service example.

Private 042d04a3a9b2788831208baf05e3172d7bb56e9d72c75fef9937196e5dae1991. Git IDs and acquisition counters from toll213/data.log. Reuses switch226 traces, no new parsing. From Slot set E to this directory and run bash "$E/replay.sh". Evidence 549379e41f2f8ddb26b75992307fb9bddc918c6532c3b40a5bcd944a8fdfa488 replayed. Next scale via exact compression of consecutive services and merging nonnegative leaf choices over each run.
