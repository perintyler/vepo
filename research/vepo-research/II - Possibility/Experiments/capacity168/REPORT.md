# Exact capacity, optimal ties and the bill distribution

Same three Vepo Git triples and single common projection of fallback167. Each query batch selects target-declared CLI-called spellings. For each path read the target blob exactly when the batch intersects both local rejection sets. Minimize transferred raw bytes at every exact batch size and count all minimizing batches. Also compute the exact histogram of the minimum bill over all subsets. Uniform measure on subsets is a mathematical control.

|Triple|Roots|Free capacity|At 10%,25%,50%,75% of full bill|Distinct bills|Greedy suboptimal ranks|Worst greedy excess|
|---|---:|---:|---|---:|---:|---:|
|021|777|153|153,154,155,764|8|609|338938|
|604|466|116|121,400,428,458|17091|341|246914|
|513|480|124|126,129,470,473|544|340|258310|

The ten-percent forecast holds on 604 and 513. Median bills over fair subsets are 1097187,1621494,1262127. The full-demand amounts are 1097187,1641020,1262127. The tail is often the full amount under this demand model. These budgets exclude planning and any transport overhead. No compiler or lexical guarantee.

## Compilation and checking

Drop inactive terms and replace nested rejection pairs by the smaller set on both sides. Merge identical pairs by summing charges. Group names by identical membership in every side. Process groups in decreasing number of affected terms then larger groups first. There are 7,44,27 groups. Zero selected names remove the group from the remaining masks. Positive selection triggers every touched side. Both sides touched earn an immediate charge. One touched side leaves a one-set trigger, neither leaves the restricted pair. Renormalize. The residual cost on remaining groups determines all future bills, permitting merging with the paid amount on the incoming edge. This specializes [edge-valued decision diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) without requiring full semantic reduction.

At group size h, combining j>0 names multiplies the number of ways by C(h,j). For each rank use the smallest child cost plus edge payment, add counts on ties and carry a realizing bitset. For unrestricted histograms use multiplicity 2^h−1 for the nonempty edge, shift the child distribution by its payment and add the empty-edge distribution. Verified every returned batch's size and exact bill, all histogram totals and first moments against fallback167. On 22488 seeded tiny subsets direct counts and histograms agree.

|Triple|Diagram states|Rank cells|Rank products|Histogram charges|Union baseline states visited|Final union width|
|---|---:|---:|---:|---:|---:|---:|
|021|14|4050|209030|56|35|10|
|604|1212|472491|1569958|798124|449041|32160|
|513|243|80489|611511|12689|17122|1728|

The strong baseline retains the union of rejected arms, multiplicity and largest batch per union. It recovers exact histograms and minima by a suffix minimum since deleting names never increases cost. It omits optimal tie counts. It first failed a cumulative state limit on 604, then completed at a 200000 resident width cap. Fewer residual states do not imply fewer operations. On 021 the union baseline gives the simpler computation if tie counts are unnecessary. Greedy adds the lowest-cost next name, ties by smallest digit. Sol capacity168's disjoint equal-side triggers of cost one for x and two for {y,z} force greedy to lose at rank two. A singleton arm per endpoint of a graph edge encodes independent set as zero bill, so general exact capacity is hard.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a. CPython 3.13.12 from Slot bash "$E/replay.sh" for capacity168 on fallback167 data. Stages exercised separately, wrapper syntax checked. Evidence b0cc7e8b708ce07277e617133015c05f00063ca092ff59c0a66ca0f60b7adfcb. Next ask whether one growing batch can realize these minima and what maintaining donor consistency across stages costs.
