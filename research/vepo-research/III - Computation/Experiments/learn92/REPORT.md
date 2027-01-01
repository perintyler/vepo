# Learn a query-independent bit from one requested shift

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Fixed parent and emission rule as emit91. The expensive part of the earlier static period index is unnecessary on untouched regions. Given a certified suffix, even a negative answer about one requested shift suffices to learn exact absence of *any* short period in the associated window.

## Local equivalence

Let X be the emission of a raw width-w block. Let Y be the exact next 2w emitted symbols, known to have period p where 1≤p≤w. The following are equivalent.

* X Y has a positive period d≤w.
* Every comparison at displacement p starting in X succeeds.

The second condition and the certificate for Y cover every p comparison, giving the first condition with d=p. For the reverse, translate both ends of any p comparison forward by d repeatedly until its second endpoint lies among the last d symbols. The shifted pair is contained in Y since p+d≤2w. Equality follows from period p there and period d along the translations. This also covers empty X. Thus the unknown existential bit is learned with X and at most the first p symbols of Y once Y is certified. This is a direct elementary reuse of [periodicity](https://arxiv.org/pdf/1904.04228), a small target for Lean. Without the suffix guarantee one failing shift would not exclude another.

## Algorithm and cost

The emit91 query samples a terminal region, certifies it directly, and works backwards. Maintain a same-scale segment tree of ternary states. At leaves these mean unknown, positive and negative. An internal positive requires all positive leaves, and any negative descendant makes its ancestors negative. Skip positive subranges, reject on fully covered negative summaries, otherwise visit right child before left. Propagation is in suffix order, including skipped positive runs. Never infer a flag when the required lookahead does not exist within the certified gap. The first failed extension learns negative and ends that query. A bit is associated only with this exact parent, emission rule, width and raw block position.

New acquisition across a stream costs O(Σw) raw probes summed over distinct learned blocks at fixed cap. At each scale this is at most n. Additional costs are endpoint and edit work from emit91 per request. For u newly visited leaves in one contiguous flag query, O((u+1)(1+log(n/w))) tree node inspections suffice by charging boundary paths and visited leaves, including one possible terminal failure. Metadata costs are separate. Dense zeroed byte arrays allocate less than 8n/W cells over scales even when no input is examined. This avoids setup decoding, while retaining an initialization cost. Temporary caches deduplicate query parent reads. The direct comparison and eager index are independent audit arms.

## Evidence

Two passes agreed. Over 186 requests on seven separately initialized parents, 1206 learned entries of total width 39376, including two false, all equal the full eager oracle. No entry learned twice. There were 4429 tree visits versus 19357 flat eager flag examinations. The client read 92021 parent bytes versus 56045 for eager after its 54697 setup bytes plus prefix tables and overlapping setup windows, and 1132564 for gaps88. An additional 2522 insertion bytes were supplied. The masked run inputs use the expanded prototype size limit only. Full target truth checks and metadata are separate.

The constant interior sweep changed phases and periods across stride 32 and 64. First request 8159 parent probes and 248 learned flags versus 8038 no-index. Identical repeat 381 probes and no new flags. Across 44 queries 32414 probes versus 352680. A single interior period character learned two negative entries across scales, and 42 later queries reached cached negative subranges. Shortened gap at the outlier learned nothing. Fixed-shape aligned workload read 72 parent bytes total with no flag acquisition. Variable-width marker series learned 458 flags but decoded 279321 sampled positions including cache hits versus 66228 no-index parent probes. On disjoint gaps the no-index baseline read 8112 versus 9936. Short gaps cost 112 versus 352. Random family gains reflect early rejection in addition to indexing. The no-index control constructs whole gap encodings and is weak on early mismatches. No net performance claim.

Python 3.13.12, seed 924. Run python3.13 -B test.py from this folder. Frozen emit91 code supplied by digest and only its lookup step is replaced. first.txt equals repeat.txt. Next determine when a previous parent's bit can be used on an edited descendant.
Evidence manifest SHA-256 198f8d508745b1548a7680dc16060835d9d2296022a541c851bf3af04b190819.
