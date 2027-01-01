# The cost of evidence when one position can return two files

Reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Intact row values and frame lengths from transport174, learned in one private repository and checked on another. Uniform independent gates. Every gate and every incident live class needs an observation. Class evidence is interchangeable within its certified class. The controller knows prices and incidence, never future gates, and cannot substitute historical records for current evidence. Each request chooses x, y or both paths for its listed rows. Intact packed replies expose both files or the gate failure. No call cap.

## Byte decomposition and instance optimum

Count a row as its quoted pin length plus its result length plus two separators. The frame absorbs the remaining array punctuation including the absent trailing separators. In the one-digit counter model headers are 108,109,119 bytes respectively, dead rows 362 each, live row bytes as follows.

| row type | x | y | packed |
|---|---:|---:|---:|
| AC twice |330|389|532|
| BC |380|389|576|
| AD |330|331|474|
| BD twice |380|331|524|

Without framing a clairvoyant optimum pays once for every dead gate. On a live row combine any separate purchases at no loss, since packing is cheaper than both singletons. Start with every live row packed. Each live row can drop at most one endpoint. Each class can be dropped at most its active incidence count minus one. A drop earns the packed cost minus the retained singleton cost. This is a maximum-weight bipartite b-matching between active rows and classes, equivalently a capacitated [network flow](https://web.eecs.umich.edu/~pettie/matching/Gabow-scaling-algorithms-for-network-problems.pdf). Every such assignment executes, giving equality. The enumerated matching and exhaustive three-way assignment agree on all 64 masks. Sum 144660 bytes. Sol supplies a general cover version for non-subadditive or preempted answers.

## Online row optimum and synchronization

With no framing, process fresh rows one at a time. A batch can always be simulated serially ignoring intermediate results. Repeats reveal no new gate information and class contents are inert with fixed per-class prices, so can wait until all gates have been seen. Every known-live row then has at least one observed endpoint. Thus at most one pending endpoint can be bought per repeat, a singleton suffices, and one is needed per pending class. This reasoning requires singleton prices constant across representatives, intact observations, and no prediction of future gates from class data.

The recurrence minimizes over next fresh row and path choice. On death delete the row. On success also add its classes to required and its returned classes to observed. Sum both continuations and weight both immediate costs by half the current number of completions. At no rows remaining pay for pending singletons. This proves the optimum by induction.

| menu | row bytes over 64 | excess over clairvoyance | worst excess | repeats | table bytes |
|---|---:|---:|---:|---:|---:|
| singles |152554|7894|380|41|769|
| with packing |147514|2854|374|13|888|

For M independent groups the row lower bound is M times the one-group expected optimum v. Simulate all other groups independently to project a joint controller. Conversely execute the serial plan per group and take a common supersequence of all possible request words. Advance each group greedily when its next symbol matches, coalescing all ready rows into one frame, skipping empty frames. No future word need be known. Even a fixed finite alphabet repeated once per maximum local step works. Thus the expected total is Mv+O(log(M+1)) if joint frames have scalable capacity, a common route, invariant row costs and observations, and logarithmic or smaller non-row overhead. With fixed headers this is Mv+O(1). Growing ID costs belong in the row term. This asymptotic model requires implicit or scalable addressing, not infinitely many distinct fixed-length identifiers. Sol notes capacity limits or per-copy routes can force linear framing. There is no claim of unlimited native capacity.

## Negative at small size

For the selected serial trees pack.py finds a least-header-weight supersequence by deleting subsequence-redundant words and trying every possible advancing next symbol. Packed menu yxbbxyxybxbxyy costs 1561 in fixed headers. The mixed model therefore beats even the unframed singles lower bound once M≥20, as the expected saving per group is 5040/64. For two groups, however, the mixed policy costs 18881792 row bytes plus 3738679 frame bytes summed over 4096 pairs. Total 22620471 exceeds the 21463375 composed cost of the price 1/4 tree in transport174. Singles cost 23414786 with the analogous serial schedule. These are row-optimal trees, with no optimal framing guarantee.

Run python3.13 -B pack.py in a private adjacent copy, Python 3.13.12. One pass with 2617 DP keys, 15832 options and 384 supersequence states. Source study and checksums in transport174. No timing or native execution. Next minimize the header term across all row-optimal trees, including concurrent choices within one group, and prove its asymptotic necessity.
Evidence manifest SHA-256 80e0fdadc6222ddde60c8c2f506b7cfce5259713fb664ab49f3372fe2f768cbb.
