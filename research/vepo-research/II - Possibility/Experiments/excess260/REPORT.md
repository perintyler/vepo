# Seven paths determine the exact cost of avoiding large batches

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Same 47-path lexical family as maps245, pinned by symbolic252/instance.json. The statistic is minimum path writes in transactions of size at most five minus endpoint Hamming distance. Same-region cost is zero by geodesic258. For a crossing, orient the endpoints x in the small region and y in the large. Indices are zero-based, labels are first occurrences of identical bytes on a path in donors243 order.

Start at zero. For each of the following four paths add one if **neither** endpoint value belongs to its listed set.

|Path|Shared values|
|---|---|
|15|8|
|18|7,8|
|31|8,9|
|43|1,6,8|

Add one more if y at path 20 is 11. If it is 10, add one instead exactly when at least one of paths 29 and 30 has neither endpoint value in its corresponding set, respectively {5,8} and {1,5,8}. Otherwise add nothing.

## Proof by local certification

Every legal route includes a crossing. The four listed paths must have a common crossing label in the indicated sets, as arc consistency verifies. If both endpoint values lie outside that set, the local term of radius259 is at least one. On a mandatory path with disjoint domains, zero extra requires its exact two endpoints at the crossing. Path 20 cannot end a crossing at 11. Ending at 10 forces common values at 29 and 30 into the two additional sets. If either fails, either path 20 or a distinct diagonal path contributes at least one.

For the upper bound cert260 rechecks the radius259 selector. Its independent components can attain the four contributions simultaneously. All others contribute zero except the 14,20 component, bounded by one and zero when y at 20 is 9. To attain zero in the residual case with destination 10, overwrite the recipe on a block. Choose (x at 20, 10) on the pivot. Use y on 14,25,26,27 and either supported endpoint on 29 and 30. The script verifies every such pair is in the crossing domains, all intervening tables are complete on these choices, and all outside assignments are supported. For edges from 20 to fixed outside paths the latter check uses only the outside recipe on source values actually compatible with the old pivot. The other free neighbors are checked universally. This joint substitution supplies the required witness. Sol emphasized that marginal consistency by itself is insufficient.

## Population

Project the [AND/OR index](https://arxiv.org/pdf/1401.3448) to six rejection bits and the pivot class. Products combine disjoint path signatures by bitwise union and multiply multiplicities. Choices add. There are 48 source and 160 destination signatures. Just 7680 combinations determine the exact histogram over 171123144827119237509063403186134124698009600000 ordered crossings one way. There were 18450 signature product terms and 6610 branch terms. Uniform crossing fractions for zero through five extra writes were 0.29191058, 0.41395671, 0.23549081, 0.05459791, 0.00404399 and 0.00000000773. Exact counts in final.log. The forecast above one in a million for the last bin failed. Two of 27 historical crossings need five. Uniform frequencies cannot stand in for historical usage.

The zero bin matched the independent front255 histogram. Direct geodesic258 optimization agreed on all 27 historical crossings, the 18-file witness and 512 seeded uniform pairs. Original proof attempt presumed absence of an edge where a table was complete. Replaced that check by universal support. Original validation passed list endpoints to a tuple checker. Both failures retained. From assigned Slot set E here and run bash "$E/replay.sh". Replay passed. Evidence 1cc4bf15006bd3ac6b3c3b964f97a4a7dae5d5ebc2ac323625206bfa38a2e36b. Next discover the minimal necessary summaries without hand-selecting paths.
