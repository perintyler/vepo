# Exact request frontier on six revisions

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, clean CLI 2bb27f6. Two-path square166 activation graph. A request chooses one path and a nonempty subset of rows. Every position is charged. Reports reveal each private gate and, when live, the complete class result. Distinct unavailable payloads are included. No state mutation in a phase. This augments the [priority matching](https://www.abari.ca/files/pdfs/BPS_TCS_2019.pdf) objective with mandatory acquisition, explicit batches and optional duplicate known-live representatives. No online speed claim for the optimizer.

## Exact finite decision tree

State (U,A,M,b,k) records untouched rows, known live rows, covered class mask, remaining additive slack and remaining calls. For completed live set V let D(V) be number of incident classes minus maximum incidence matching. The certificate is 6+D(V). Thus initial allowed excess B means total repeat positions ≤B+D(V). At a node b=B minus repeats already paid. Test every path, subset S of U and subset R of that path's still missing active classes. Include one known-live representative per member of R, even permitting a hedge on a class queried through S. Nothing else on a previously tested row can add information. Fix class payload values independently of all gates. Conditional on S turning up exactly W live, remove S from U, add W to A, add R and the selected classes of W to M and subtract |R|,1 from b,k. Every branch is consistent with a fixed input. Sol independently validated the normalized actions.

Terminal cost is zero when U is empty and all active classes are observed, subject to b+D(A)≥0. Minimize lexicographic total repeats then total calls by summing all child costs plus 2^|U| times (|R|,1). Uniform complete masks, no empirical weights. A branch is infeasible if the smallest b+D(V) is negative, if the all-remaining-dead case requires too many calls or repeats, or if no live rows are known and fewer than two calls remain with unresolved gates. Costs are nonnegative for pruning. Every normalized policy needs at most four known-live repeats since each purchases a fresh class. Thus B=4 covers unrestricted totals. Total uniform optimum was identical at B=2, and from four calls also B=1. The latter was infeasible for two and three calls. CHALLENGE.md supplies a separate paper proof of the four-call lower bound and a weaker five-call aggregate lower bound. The stronger six-call necessity uses exact enumeration. No zero-excess policy exists by the square trap.

| call cap | optimal positions over 64 | excess | total calls at that optimum | measured bytes |
|---|---:|---:|---:|---:|
| 2 |496|72|127|191763|
| 3 |448|24|182|180690|
| 4 |432|8|217|178833|
| 5 |426|2|231|178219|
| 6 |425|1|297|184849|

The certificate sum is 424. The square166 batched expansion also attained 425 in 359 calls. Six-call policies saved 62 of these calls. Extra cap seven or eight did not improve either objective. Measured bytes are for one selected optimal tree, with no byte optimality claim. opt.py stores 38700 value states in the unrestricted pass and counts 713329 child evaluations. The resulting six-call table has 64 action states.

## Native and replay

Each of two fresh private fixtures included 36 additional shared-loss and restoration cases after the 64 masks. With this changed weighting the six-call tree costs 647 positions in 453 calls vs expansion 641 in 503. The five-call tree costs 648 in 351 calls, 268995 wire bytes. The two-call tree already beats full vectors on both positions and calls, 778 in 199 vs 1200 in 200. Every policy uses four warm parses. All seven methods matched 2400 ordered and singleton destinations each. Rotating cold controls matched too. 114 byte-checked withdrawals and restorations, 169 Vepo launches, 2803 requests, 9756 positions per fixture including controls. audit.py replayed all 700 method-snapshot pairs on square166's previously captured first repository, matched the actual schedules and rechecked DP totals.

Python 3.13.12. Use a private adjacent copy without generated policy files. Run python3.13 -B opt.py with each of 1,2,4. pregrid.py is the original matching dependency used in the three passes. grid.py keeps that implementation intact and adds table execution. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 library L and repeat with a fresh root for payload2. Run audit.py payload1.json payload2.json beside the recorded square166 folder. Test logs contain base and pin IDs. Next study synchronization across independent copies when all share a global path choice.
Evidence manifest SHA-256 2048340b037ce8a4b383b7ff800e971eea24f65e66432d2fd002e410881ebb4f.
