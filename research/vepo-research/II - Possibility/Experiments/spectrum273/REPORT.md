# Adaptive grouping succeeds on three libraries

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Original lexical A-D, fixed declaration rules. Choose use keys independently. Measure minimum k≥1 connecting the whole legal family using at most k changed files per step. This counts masks in a sensitivity study. These are neither probabilities of correctness nor counts of distinct induced families.

|Library|Original use records|Live records after uniform folds|Different effects|Cached states|Without cache|All-on k|
|---|---:|---:|---:|---:|---:|---:|
|A|3557|97|10|572|803|5|
|B|3826|152|29|abstain|abstain|5|
|C|3741|96|11|220|291|3|
|D|3856|97|10|572|803|5|

Exact integer histograms in fixed.log have total weight 2^live, multiply by 2^(original minus live) for full weights. A and D have identical live histograms with all capacities one through five attained, including 56779040467515832266231 settings at one. C attains one through three. All-on values agree with transfer263 and bridge247.

Apply kernel272 folds at each decision. Branch on all remaining bits of identical nonempty incidence, choosing the largest cell support first. There is one setting with none on and 2^m−1 with any on. Update every affected cell. Recurse and cache by reduced domains plus every unconditional exclusion and every remaining cell mask. Empty effects contribute powers of two outside the cache. At leaves apply Prim to the Hamming graph of legal representatives. The heaviest added edge gives the least connected threshold by the cut between the preceding tree and remaining vertices. The method combines weighted decision diagrams and uniform folds. Sol's repeated equality control through 100 bits illustrates why multiplicities matter. Two hundred seeded tiny instances matched exhaustive BFS histograms with and without caching.

The first implementation incorrectly erased overlapping activators on the off branch. The oracle caught this on case index one. Discard main.log and tiny.log as evidence of correctness. The original also hit the 50000 state limit at B. The corrected pass omitted B recursion and reports its all-on capacity and incidence only. The B prediction remains unverified. Next explore a dual algorithm propagating minimal disabled sets through the Hamming graph.

From Slot set E here and run bash "$E/replay.sh" with transfer139, midpoint174 and history118 caches in order. Corrected stages run separately and wrapper syntax checked. Evidence b2bd1b63b2a14638284bfe8d8f5ad369ad811f2a0f8d8d9f6993abd6614bbe72.
