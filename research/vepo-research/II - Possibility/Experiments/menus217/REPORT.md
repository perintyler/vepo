# At most five legal bases attain full information on every batch

Exact minimum menu sizes for three historical and six midpoint Vepo triples. Fixed agreements and charges of toll213. Workload is any subset of target-declared CLI-called spellings. Require one legal binary base for that whole batch, with transient target-file overrides wherever the base fails its syntax observations. Optimize raw overlay bytes. Select the base after seeing the batch from a menu fixed before seeing it.

|Triple|Root count|Positive / negative group count|Global candidates|Minimum|Lower witnesses|
|---|---:|---:|---:|---:|---|
|021|777|49 / 2|2|1|nonempty|
|604|466|29 / 3|2|2|2 singletons|
|513|480|26 / 4|5|5|3 singletons, 2 pairs|
|120|228|2 / 8|1|1|nonempty|
|144|162|13 / 4|4|4|4 pairs|
|168|122|8 / 6|2|2|2 singletons|
|192|99|12 / 8|4|4|2 singletons, 2 pairs|
|216|80|6 / 6|1|1|nonempty|
|240|66|17 / 5|2|2|2 singletons|

Every case resolved, against the forecast of one open. The exact bases and witness masks appear in main.log and the independent audit. No per-subset optimization is required after compiling the menu. E.g. 513 has 2^480 workloads on 1241514528 legal bases. Five choices suffice, and a smaller menu always loses for at least one workload. This is universal coverage, distinct from the single prior optimum in prior216.

## Proof

At positive charge paths include a positive preference for its group if any spelling rejects old but accepts new. Include the negative preference if the opposite can happen. Both can be present for one group. A batch makes no distinction at a path where both versions pass or both fail. Wherever it distinguishes them, a single spelling witnesses a global preference. A legal base preserving every preference satisfied by another is therefore never worse. The preference graph here includes conflicts even between demands that cannot be activated together. Omitting such edges risks an impossible base.

For each positive group take its closed prerequisite set intersected with the negative groups. Enumerate distinct unions of these neighborhoods by processing one neighborhood at a time, adding its union with each earlier result. For each union Z take every positive group whose neighborhood lies within Z and close downward. Exactly Z of the negative groups are now selected. To dominate a given legal base take the union of the neighborhoods of the positive groups it selects. This preserves every positive preference and can only improve negative ones. Hence replacing each menu member by a candidate preserves every optimum. This is the bipartite maximal independent set construction, related to [maximal biclique enumeration](https://doi.org/10.1007/978-3-540-24650-3_36), here used for a universal menu across varying costs. With h distinct neighborhoods and M unions the enumeration takes O(hM) bitset unions, plus reconstruction, mask extraction and pricing. Worst case 2^h. Sol supplied a tight obstruction. Two independent roots per incomparable file each uniquely preferring a different arm at that file alone force every assignment via one matching root per file.

Every nontrivial optimum has as many batches with pairwise disjoint optimum faces as candidates. audit217 checked additive closure optima independently on each witness and rejected each pairwise intersection by the exact pin and equality test of prior216. This lower bound applies to arbitrary legal bases. At 021 the second candidate dominates. The only path preferring the first costs 338938. Every one of its 612 possible activating roots forces favorable paths of total weight at least 1625541 even under all allowed extra roots, since their veto sets lie within this path's veto. This proof avoids relying on the earlier expected value calculation.

Small cases certified by enumerating hit signatures on differentiating paths as a second check. Broader ones used singleton and pair signatures plus full, e.g. 844 test signatures at 513 and 139260 price checks on 33 paths. These samples alone cannot prove coverage. Checked whole and singleton totals against curve215 and 39886 tiny prices across 96 fixtures for pointwise candidate domination. Discovery costs and pinned IDs in toll213/data.log. No compiler, elapsed or transport claim. Private 7a1991c2c54fbef6a113eb261f8f2858eac42e3a556f38c801794e0b277641a7. From Slot set E here and run bash "$E/replay.sh". Passed including evidence 321cf1e33b4d92d2496976d1076bd56c3ce2254a105d7facad952644a333bc19. Next build guarded software to derive these menus directly from three revisions, certify minimality or expose bounds, select a base and verify its actual answer.
