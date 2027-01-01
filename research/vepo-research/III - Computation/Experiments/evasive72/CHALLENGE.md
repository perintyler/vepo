2026-12-19T14:32:16Z
# Independent challenge to the two-block depth conjecture

Inference cost unknown. Paper proof.

Let each block consist of independent binary positions, with all assignments permitted. A deterministic query reads one position and the output may take values in any finite set. Block symmetry expresses the output as a table F(i,j), where i and j are the two block weights. A block is relevant if some adjacent pair of weights along its axis changes the output.

The conjecture holds. Ignore irrelevant blocks, whose values can be fixed for a lower bound and skipped for an upper bound. For a single relevant block of size n, induction gives depth n. When n ≥ 2, the first query leaves the restrictions on weights 0 through n−1 and 1 through n. If both were constant their shared weights would force the same constant, contrary to relevance. The base n = 1 requires one query.

For two relevant blocks of sizes a and b, induct on a+b. Suppose the first query is in the first block. If a = 1, at least one of its two rows varies in j because the second block is relevant. That branch requires b more queries by the single-block result. If a ≥ 2, the branches are the two rectangles on first-axis ranges [0,a−1] and [1,a]. They overlap in at least one full column, meaning all j at a fixed i. Suppose neither branch retains both relevant axes. If both are independent of i, the overlap identifies their j-functions and the original table is independent of i. If both are independent of j, their union is independent of j. In the mixed case, the branch independent of i is constant because its shared column lies in the branch independent of j. Hence the union is again independent of j. Every case contradicts relevance of both blocks. Some branch therefore retains both axes and costs (a−1)+b more queries by induction. Interchange the axes for a first query in the second block. Reading every position in the relevant blocks attains the lower bound.

Three blocks already break the conclusion at their smallest positive sizes. Three singleton bits s, x, y with output x when s=1 and y when s=0 are all relevant. Query s and then the selected data bit for depth 2. Depth 1 could depend on at most one bit, so 2 is exact. This establishes two as the largest universal block count for the stated theorem.

Worst-case depth does not imply a comparable expected cost even under independent fair input bits. The AND of all n positions, split into any two nonempty blocks, has every position relevant. Any correct deterministic tree must keep querying after a prefix of all ones and can stop at the first zero. The optimal expected cost is therefore ∑ from k=0 to n−1 of 2^(−k), or 2−2^(1−n), while the worst-case depth is n.
