# Coalescing time by common optima on all intervals

Replace a contiguous block of services by their sum. Require that for any legal sequence of ideals on that block there is a constant ideal between its meet and join with at least its aggregate gain. This condition preserves the entire efficient frontier of raw overlay bytes and total switched files. The converse for cost frontiers alone is not asserted.

**Correction to PLAN.** File prices must stay fixed across the path for the distance argument. Different exterior prices can make moving a switch more expensive, as recorded before evaluation in CAVEAT.md. For any coordinate the constant value occurs somewhere in the original block. Keeping that occurrence alone cannot increase its binary variation by the triangle inequality, including transitions to either existing neighbor. Free global endpoints work too. Conversely a constant plan expands exactly.

## Pairwise criterion

The required property holds exactly if every interval [a,b] of ideals has a simultaneous maximizer of all the services restricted to it. For necessity take a maximizing choice per service on that interval. Any matching constant attains every individual maximum. For sufficiency use the interval between meet and join.

Sol proved that pairwise testing on every interval suffices even for arbitrary gain functions. In an inclusion-minimal bad interval choose x attaining the most individual maxima. For any missed criterion take a maximizer y. The interval between their meet and join must be the entire interval, since otherwise a common maximizer inside it would increase the count. Thus y is the unique relative complement of x, namely a union (b minus x), hence the unique maximizer of the missed criterion. Pairwise compatibility forces y to maximize every criterion, a contradiction. Contiguous compatibility is hereditary. Taking a longest compatible prefix minimizes the number of segments, since cutting that prefix out of an optimal segmentation cannot increase the number of remaining segments.

This concerns restrictions of modular objectives on the ideals associated with [Stanley's order polytope](https://www-math.mit.edu/~rstan/pubs/pubfiles/66.pdf). Checking opposite signs at one coordinate detects necessary conflicts using a one-coordinate interval. **Matching signs are insufficient.** A hub and leaf with gains (−1,2) then (−3,2) prefer full then empty. On a rooted component with only maximal non-hub negatives, after excluding single-coordinate conflicts, intervals requiring the hub have a common maximizer by taking all favorable possible leaves with prerequisites. Intervals allowing both hub values are [empty,b]. Conditional on hub-on, all positive non-hub gains available in b can be earned together, with all negative leaves omitted. Therefore search for an ideal b with strictly opposite signs of hub gain plus the available positive gains. The code branches by including a block and its prerequisites or excluding it and all descendants. Upper and lower bounds prune the search. This can be exponential. Even with a star and the same positive integer leaf weights twice, give the hub gains 1−T and −1−T. A conflict exists exactly if some subset sums to T, a direct subset-sum reduction. The proposed polynomial general rooted test is therefore unlikely.

## Historical evidence

Trace-specific sign clamp applied first. All eight synthetic workloads gave the same segmentation lengths under the necessary sign test and exact interval verification. Use signs as a filter only.

|Workload|Services|Equal neighboring vectors merged|Certified segments|Efficient points|Supported|
|---|---:|---:|---:|---:|---:|
|604 single|16|12|3|9|2|
|604 cycle|16|16|16|169|9|
|604 mixed|128|112|11|7|2|
|604 sparse|128|128|12|118|12|
|513 single|16|10|3|8|2|
|513 cycle|16|16|16|42|16|
|513 mixed|128|42|6|5|5|
|513 sparse|128|68|19|12|12|

At 604 sparse, 213 comparisons and 424 branch probes, then 99191 frontier products and 7751 retained entries. Two whole-order cuts used 2253665 residual visits. Unlike operations, no speed claim. All lifted final plans were legal and matched raw rejection-mask prices and change counts. Every 16-step frontier agreed with caps233. All eight matched full cuts at 1 and 1000. On 128 tiny systems checked 2872 intervals, 15213 direct triples on orders of size up to four and all tiny frontiers before and after compression. The tiny extra count tests a direction already impossible by singleton intervals.

Private 042d04a3a9b2788831208baf05e3172d7bb56e9d72c75fef9937196e5dae1991. Exact Git triples and discovery counters in toll213/data.log. Workloads from suffix231, syntax model of overlay218. From Slot set E here and run bash "$E/replay.sh". Replayed with 57279394d7dd07d4d4bee31575e53e12f390a64c42fe7eca3a0ef4db8d8216f5. Next address a serious adversary, repeated workloads with incompatible adjacent services where every prefix merge fails.
