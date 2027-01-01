# How much memory buys another verification wave?

For all 106 ordered Git ancestry proofs, 308 first fetches suffice. With no row reload, the exact minimum capacity to verify them in three simultaneous blocks is 159 rows. Two blocks need 166 in original order. One needs 308. This includes lower bounds against alternative proof choices. The synchronous receiver realizes the three-block solution with the exact original answers. No concurrent execution or timing is inferred.

## Contract and algorithm

Use 30-reader's two-tip observer on a common immutable, always readable DAG. Trust only the query and actual parent rows. For each pair return maximal tips and both minimum-distance comparison choices with ranked-ID ties. Require agreement on all finite acyclic completions, allowing fresh ranks. Every proof in one block needs its complete row set resident simultaneously. A row cannot be fetched twice. Capacity counts parent rows only. It excludes metadata, answers and transient verifier state. In particular this is a model of evidence storage. If a provider can fail or attempted reads are observed, sharing can change the semantics.

For fixed row sets and query order, mark each row's first and last occurrence. A block needs precisely the intervals meeting it. Extending a block adds just newly introduced rows. Every subblock needs a subset. Thus taking the longest feasible prefix minimizes block count by trimming an optimal partition at that boundary and inducting. Precompute first and last counts and maintain both the current peak and carry across a cut. Expected linear work in incidences plus queries with standard hash maps. Sol waves_review independently derived this proof and warned that explicit listings of all retained sets need not be linear. This is a form of interval layout. With free order the minimum capacity equals one plus pathwidth of the row co-occurrence graph. A schedule's live sets give a path decomposition. Conversely every proof is a clique, so its row intervals in a path decomposition have a common bag by the interval Helly property. Assign it to one such bag. Compare [graph searching and linear layouts](https://fedorvf.github.io/articles/2005/2005a.pdf).

The receiver accepts candidate row sets and 30-reader frames. It refuses an infeasible schedule before fetching. A frame can request only supplied tips or their revealed ancestors, and every requested row must belong to the proposed set. Exact set equality and the per-query proof are checked independently. Keep earlier rows until the end of the block containing their last use. Missing evidence can return no answer. Provider errors propagate. There is no trust in the proposed plan's correctness.

## Lower bounds independent of proof selection

Use the 971 singleton obligations from 32, rechecked by withholding one row at a time with all others present. Their union has 308 rows, all used by the supplied plans. Pair (318,107) requires 159 even alone. At capacity 159 it fills a block, so all 60 queries with an additional mandatory row must go elsewhere. Their mandatory union contains 169 rows, precluding two blocks even if order changes. For the original order minimize the maximum of the two mandatory union sizes across all 105 cuts. This gives 166. These are necessary conditions even for a combined observer because changing one component changes the vector.

## Measured replay

Python 3.13.12 on 469 Git commits. At 159 rows greedy returned half-open blocks [0,2), [2,48), [48,106) with resident counts 71,159,142. New fetches 71,95,142 respectively. All 106 answers matched. At 166 the first two blocks combine. At 308 everything fits. Rejection at 158 issued no reads. Sorting by decreasing proof size increased the required peak to 170. A distinct LRU control at capacity 159 in original order also needed 308 fetches, compared to 474 after that sort. Thus the natural history order is a strong baseline on this panel. Unit tests checked all 768 length-four sequences of subsets of two rows crossed with capacities zero through two against all cut sets, plus stale proposals, provider errors and retention across gaps.

Clean Vepo 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Parent 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538 to 9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0 op 3126. Three new research files only, MCP guarded edit and reads, explicit sync, CLI bytes and modes verified including 104 older overlays. Scoped configured formatting passed with host lockfile advisory. No Rust tests selected. Five direct Python tests passed. Receiver and lower-bound scripts replayed with Slot modules first. Usage reported one historical read/not_found and no new native failures.

From assigned Slot set X to Algebra Experiments, use assertions and pipe failure propagation

    export PYTHONPATH="$PWD/research/delta-algebra:$X/32-hitting:$X/34-bundle"
    python3.13 -B -P -m unittest -v test_row_hint test_proof_waves
    for f in first waves real ordered; do python3.13 -B -P "$X/36-order/$f.py" | diff - "$X/36-order/$f.txt"; done

No CPU or inference cost estimate. Next ask whether sharing survives a richer observer, including failed reads.

Evidence manifest SHA-256 6da53137c66c70260a014a82a76c118f990295570a33f01fe8d17fd25fccc6f3.
