# Closing four large-price gaps and disproving universal free affinity

All four unresolved historical cases from repeat235 now have exact free-end answers at a trillion copies. Use the same fixed-period target lookup workloads, clamped order, integer prices and boundary proof. In each case one boundary period on either side sufficed for all N≥3. Also cut the N=1,2,3 open horizons independently. All three agree with the same formula. Thus these four formulas hold for all positive N.

|Triple|File price|Exact minimum total bytes plus fees|Verified price source|
|---|---:|---:|---|
|604|100000|973836 N|zero|
|513|100000|2671028 N − 181666|open two-period flow|
|144|100000|1604052 N|zero|
|240|100000|35055 N|zero|

Try zero seam prices, then route the conjunction flows from the middle transition of the open problem for two copies. These are candidate dual vectors only. For each accepted result check the one-period optimum with initial reward and final charge equals the closed score. Verify the two priced boundary maxima sum to the scores of explicit sections joined to the repeating optimizer after accounting for one omitted closing fee. The resulting upper bound on gain equals a feasible compressed witness. Whole-order legality and rejection-mask bills checked after lifting. At 513 this stage used 206867 residual visits including the three small horizons and unsuccessful zero prices. The initial failures remain in repeat235. Together those studies certify all 27 cases, including three trivial one-position workloads at three prices. No enumeration of states or linear unrolling at the target horizon.

## Why finite extrapolation fails

A 1367-instance search stopped at 12 departures from affine growth, after 1247720 explicit transitions. Sol independently found a smaller two-file chain. Generalize to any integer price w≥3 per changed file. List gains by ideal sizes 0,1,2 for successive services A and B.

* A pays (0,w+1,−2w).
* B pays (0,−2w,w−2).

The optimum closed score is zero. The free maximum for N copies equals **max(1,w−N)**. Hence the onset of the final affine law cannot be bounded by the number of files and period length alone. This parallels the parameter dependence of [long-walk transients](https://pubsonline.informs.org/doi/10.1287/moor.24.2.414) inside a fixed modular ideal model.

At A replace size two by size one, recovering 3w+1 and costing at most 2w. At B replace size one by zero for at most 2w, recovering 2w. Now A selects 0 or 1. At B choose 2 precisely when both adjacent A selections equal 1, or the left one equals 1 at a free final end. In that case the edge costs are the same as for 0. Otherwise choosing 2 costs at least 2w extra and earns only w−2. The circular score is at most minus the number of active As. On a path let m count active As, r their runs and a,b the first and last A bits. The gain is −m + wa − (w−2)(r−b). Activating all gives w−N. If the first A is inactive the score is nonpositive. If active with any later inactive A, then r−b≥1, giving at most 2−m≤1, attained by the first A alone for N≥2. Verified all prefixes through 2w on six values up to 1000.

Private 042d04a3a9b2788831208baf05e3172d7bb56e9d72c75fef9937196e5dae1991. Full Git IDs and discovery in toll213/data.log. Replay from Slot with E this folder via bash "$E/replay.sh". Passed with 8bca5a712c9377209d08dc91623c2079bbe7b855ac87490eed227c71ab0f79bc. Next construct time-varying dual prices checked by affine interpolation across arbitrarily long open schedules, including the long transient.
