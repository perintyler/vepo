# Latin squares of independent Vepo edits

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Eight independent synthetic commits over one common tree with eight distinct original Go blobs. Eight full-ID-guarded batch edits, replacing all paths with rotations of the same eight malformed Go sources. Verify every saved replacement by readback and digest. The same edited object now crosses both revisions and paths.

## Contract

One stable snapshot. Probe a cell by a native singleton-path report, batching rows sharing that path as desired. A missing base commit stops its own row. A missing original Git object stops its own column through any live row. Otherwise the edited object class (row+column mod n) supplies either a CAS failure or a complete file record. Classes can fail independently. Other prerequisites fixed. Test missing common tree separately. Retain every actual error and check recognized identities. Rebind only path and recipient metadata of matching-language, matching-mode, same-digest classes with current gate evidence. Reconstruct each singleton and each full order under native first-error priority. The claims require this proven incidence and quiescence, and exclude path-sensitive diagnostics, path-dependent options, ambiguous errors and mutable observations between calls. No historical status reuse.

## Exact singleton bound

The all-live case is a cover of a Latin square. [Best, Marbach, Stones and Wanless](https://link.springer.com/article/10.1007/s10623-018-0499-9) give the relevant cover results. For odd n the diagonal hits every color. For even n=2m an n-cell cover would have total row plus column sum 0 modulo n but total color sum m. Instead take (i,i) for i<m and (i,i+1) for m≤i<n−1, then (n−1,m) and (n−1,0). This hits every row, column and color. The eager policy batches the extra cell with column zero.

Sol derived a sharp worst-case bound with independently varying gates, 3n−ceil(2√n). For necessity activate r consecutive initial rows and c=ceil(n/r) columns at multiples of r. All colors occur. Distinguishability requires n−r failed row observations, n−c failed column observations through live rows and n independent class observations. Minimize r+c by splitting ceil(2√n) nearly equally.

For sufficiency probe one unknown column in each row, preferring any unseen color, with a tie preference for the intact construction. A row failure leaves the column unknown. With r>0 live rows, n−r columns remain to test. In each use any known live row giving an unseen color if possible. Then fill each remaining reachable color once, grouping by column. If k colors are reachable and s seen before filling, cost is 2n−r+k−s. A duplicate color observed in the first phase implies s≥n−r+1 since that row had at least that many distinct colors in untested columns. This gives ≤2n−1. Otherwise every live column whose probe duplicated a color had its entire live neighborhood already covered. Thus the s columns giving new colors span all k, so s≥ceil(k/r). This argument works with the implemented local preference, without a global search of remaining columns. The cost is ≤3n−r−ceil(n/r) as required. With zero live rows n probes suffice. This is an oracle result with distinguishable faults and unknown reports.

## Live results

Two independent runs gave identical schedules. Per run 71 snapshots including intact, all disabled at each layer, root absence, private and joint failures, isolated live rows, 32 seed-148 mixed cases and restoration. All seven policies exactly matched all 5680 per-destination reports per run. A fresh stream also matched one rotating order in each snapshot. Uniform availability of identical CAS content across paths was tested again after restoration. The exhaustive abstract check across 65536 row and column masks found worst cost 18 on 396 masks. The native sample reached 17.

| policy | positions | calls | sent | received | planning color lookups |
|---|---:|---:|---:|---:|---:|
| full singleton vectors |4544|568|323760|1393605|2323|
| skip disabled rows |3130|561|228784|975950|2323|
| initial column vector |1131|613|96619|380491|3573|
| diagonal and repair |973|860|94431|351098|1784|
| fixed near transversal |898|853|89168|327696|1674|
| eager intact cover |940|833|91302|338705|1545|
| adaptive |895|853|88967|326817|4940|

Each persistent stream parsed eight files. The adaptive policy saves submitted cells and bytes at additional request cost. The fixed near transversal almost ties it with fewer planning lookups. Intact eager used nine positions in eight calls against 64 in eight for full vectors. On all disabled rows pivot used one call, eager eight. Counted color lookups exclude output assembly, which is still necessary to emit independent reports. No claim of timing or lower parse count.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L. Repeat in a new private root and run audit.py on both payload files. Each run used 177 launches, 5930 requests, 27559 positions including reference and controls and 361 checked withdrawals and restorations. Run nice -n 15 python3.13 -B model.py separately with 0, 1 and 2 to partition gate masks. Logged lookup counts precede two extra boundary checks in each partition.

Next test unrestricted incidence matrices. The cost of a failed probe can be paid by a newly disabled gate and the cost of a healthy one by an unseen class. This suggests a minimax expression in terms of the most demanding live submatrix.
Evidence manifest SHA-256 54fb6fbf118a782cad27de3bd6e21404f3a21350decac68c7883a76db58d4105.
