# How much reconstruction survives lexical constraints?

The same three retrospective triples as nearest41 give the following exact integer costs and bounds. A line insertion or deletion costs one. A substitution costs two. Enforce all mixed lexical clauses of the hunk compiler from Delta c63bd0f96402f44f097d2408049f20586cf653be44e3478851230d9e20bedca6 on Git d6036f206787580a4b0f6d8548b43e1579589ecf. The file comparator ties all hunk decisions of each path together under exactly those same clauses.

|Triple|Raw file|Lexical file optimum|Raw hunk|Certified lower|Witness upper|Saving vs lexical file|
|---|---:|---:|---:|---:|---:|---:|
|021|3744|13209|3024|12243|12243|966|
|604|6798|20605|4354|9531|9541|11064|
|513|3591|11225|1617|5862|5862|5363|

The hypothesis of beating unrestricted per-file on any triple is **refuted**, even at the lower bounds. Both sweep directions give identical costs here. The ten-edit gap is unresolved. The witness is a mask of edits with an independently checked projected source, no parser or build guarantees. These are three overlapping Vepo histories, no estimate of expected performance on other software.

## Cost transfer

Write f(x) for one path's edit distance when its bits are fixed. Let m be its unrestricted minimum. Start residual r=f. In site order for each constrained variable i, take c_i(b)=min_{x_i=b} r(x)−m. Replace r(x) by r(x)−c_i(x_i). Both conditional minima then equal m, so the global minimum remains m and no assignment costs less than m+Σc_i(x_i) under f. This is a pointwise lower bound. Computing all costs independently on the original f can double count one lost alignment.

A reverse alignment pass saves ordinary suffix rows after constrained sites. For each arm the residual minimum is min_j (prefix through this arm on first j target lines + suffix on remaining n−j). Every alignment cuts at some such j, including when a word is empty. Conversely concatenate alignments there. Earlier prices occur only in the prefix, so suffix rows stay valid. Subtract the scalar price from the entire arm row before its pointwise merge. This preserves 1-Lipschitz slopes including at negative offsets. One reverse and one forward pass compute the complete minorant, with two extra scalar scans per priced site. See nearest41 for threshold update and traceback.

Sum the path constants. For site i add c_i(0) and maximize c_i(0)−c_i(1) for selected sites under the clauses, via the existing exact closure solver with branching on violated non-implication clauses. To realize the upper bound pin every priced bit to this solution and optimize free bits using exact alignment again. The checks rematerialize, rerun pairwise bit LCS on source bytes and independently rescan lexical providers and uses. The file comparator needs a single unary per path plus equality arcs and the original clause set.

This is a specialization of projection and cost redistribution in [Lee and Leung](https://www.ijcai.org/Proceedings/09/Papers/099.pdf), combined with [maximum closure](https://publications.polymtl.ca/6083/1/EP-R-75-60_Picard.pdf) and [graph alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6761980/). The specific result is a bidirectional cost sweep and verifiable sandwich on real revisions. No claim of priority. Sol minorant_review checked the residual invariant. The two menus P or PA, Q or AQ against PAQ have scores 1,0,0,1. Equality constraints cost one despite zero unary prices. A genuine dual obstruction even for arbitrary nonempty binary menus. No analogous claim about automatic occurrence of this example in SequenceMatcher.

## Evidence

Of 240 directional tests on 120 seeded tiny systems, 191 proved optimal, 36 upper witnesses missed, 24 lower bounds were strict. All inequalities held on all 5040 enumerated vectors (239668 scalar cells). Seed 4201. Real runs made three cuts per frame with 199211,114670,59647 residual arc visits including the comparator. Of 556,447,333 priced variables, 554,444,330 had unequal prices. Respectively 1228945,924702,866315 row updates, 50812111,41614279,41511725 nominal 64-column blocks, 33021266,23217202,19345022 scalar columns including merges and marginal scans. Nominal peak vector allocation estimate ≤13327461 bytes per path, excluding Python object overhead. These totals include both directions, verification and file baseline. No timings, language enumeration or Pareto table. All caps held.

Use CPython 3.13.12. From the assigned Slot run bash "$E/replay.sh" with E the minorant42 folder, optionally pass both existing cache directories. Shell syntax checked and constituent tests run separately. Uses frozen nearest41 manifest c02253a19b992329ce7a3a0ab39c61716ea6d0b4d495f6c38848404de17fa122. Own evidence c87b456942650b7f58396e7d7ab19fdcab224b50978d6ce5e756c7c16b472043. The exact pair → target Git triples are

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9

Next use the residual localized by file and closure sensitivity to close the ten-edit gap. Is a small conditional certificate sufficient?
