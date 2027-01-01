# One fixed reply works for every later forest join

Saved 6b86ffcdbaa51e2f7e6e84919d50ef0cf2e6052afebc97fd15d5ce75c8d02dce, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 46c484461e99242fa2fe2c76cb4dd3568909b31878f0ead932408f77d0ac1eae. In F460, the all-zero transcript on any tree alone retains at least 4^k(2,3,5)[r] states. As in the [monomer-dimer model](https://collaborate.princeton.edu/en/publications/theory-of-monomer-dimer-systems-2/), each doubly marked edge belongs to a matching and each unmatched vertex has 3−degree private choices. The sharp bound below uses the specific degree-dependent weights.

## A cone of messages

Use the F460 marked/unmarked counts (a,b) with no swaps. Empty children have (1,1). The ratio a/b stays in [1/2,1] because it is the reciprocal of the sum of two child ratios. Compare a pair to its template using every score a+λb with 1≤λ≤2. After combining with (c,d) the new score is

    bd+λ(ad+bc) = λd [a+(1/λ+c/d)b].

The new coefficient also lies in [1,2]. We may replace each child by its template lower bound in turn. The templates are 4^j times (1,1), (1,2), (2,3) at subtree sizes 3j+s for s=0,1,2. For child residues 00,01,02,11,12,22 the unscaled outputs are (1,2), (2,3), (3,5), (4,4), (6,7), (9,12). Compare with the templates after carrying at λ=1,2, which suffices by linearity. In particular (6,7) dominates (4,8) in this order. Close at a leaf with λ=2. Isolated vertices have three choices. Sol join461 independently obtained a chain-moving proof in review.md.

## Feedback lower bound

Allow a sequence of adaptive pair reads that forms a forest, with distinct incident sites, followed by a final simultaneous batch of direct and paired reads. The earlier reads may stop based on replies. Always answer zero until the final batch. In the revealed final batch take a maximal collection of pair edges extending the forest without cycles. Answer those zero too. Every queried pair now lies within a single tree. For a tree of size n the n−1 answered questions leave at least the displayed number of states. Each remaining fixed question is internal to one tree. Its tree's answer vectors must identify that entire factor because states across trees are independent. Thus the earlier reads and these final tests together require at least ceil(5n/3) per tree, summed before rounding globally. In particular this holds for two rounds whenever the first batch is a forest. This resolves the obstacle of cross-component questions for this case. Earlier direct questions or cycle closings before seeing the final batch are outside this argument.

Python3.13.12 -B offline.py reproduces first.txt. All rooted subcubic shapes through size 16 have the claimed minima and the seven finite score iterations retain one template per residue. The small dyadic values are exact. 79232 operations with replay, inference unknown. Next build a two-batch decoder and address arbitrary early cycles.
