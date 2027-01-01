2026-12-19T17:47:25Z

# Independent paper challenge

One review. Inference cost unknown. The general minimax claim remains open here. Splitting groups with different orders gives no improvement when \(1\le d<p\) and \(n\le p-d+1\), or when \(d=2<p\).

An unfinished row with observed failure set \(F\) must query every path outside \(F\) and omit every path in \(F\). In the compatible completion where \(F\) is the entire private failure set, an appearance that repeats an observed failure consumes the only remaining appearance, and a successful call omitting a path loses its payload. Prior failed calls provide no payload. Consequently, each call serves unfinished rows with the same observed failure set.

## Sparse rows

Assume \(1\le d<p\) and \(n\le p-d+1\). Assign each row its full private failure set when it first appears, processing rows of a batch sequentially. Delete the first failures of previously assigned rows from the current order, then choose the first \(d\) surviving paths as that row's private failure set. At least \(d\) paths survive. The new row's private failure set omits each earlier row's first failure. Every positive-depth state of an earlier row contains its first failure, so no positive-depth state can be shared by two rows. Each row requires \(d\) calls at positive depth, including the final successful call. At least one initial call is necessary, so the bound is \(1+nd\), attained by starting every row together.

## Two failures

Assume \(p\ge3\), \(d=2\) and \(n\ge1\). The exact bound is
\[
1+\min(n,p-1)+\min\bigl(n,\tbinom p2\bigr)+\mathbf 1_{n>\binom p2}.
\]
For the first \(\min(n,p-1)\) rows use the sparse construction with two failures. This produces distinct first failures and distinct terminal pairs. If \(n>\binom p2\), use the next row for a singleton at the unused first-failure path. Give the remaining rows unused terminal pairs until the pairs are exhausted or all rows are assigned. Each specified singleton state and terminal pair forces a separate call. The assignment permits different orders in different initial calls.

For the upper bound, query all rows in one initial call, keep a common order, and group by the observed failure set. There are at most \(n\) first failures and at most \(p-1\) first failures before the last path in the common order. If the last path also occurs as a first failure, its row consumes one of the \(n\) rows and contributes no terminal pair. When \(n\le\binom p2\), that singleton state therefore costs one unit of the pair bound. When \(n>\binom p2\), the pair count is instead bounded by the number of distinct pairs and all \(p\) first states may occur.

These bounds use \(d<p\), so every row has a successful payload to recover. If an empty success is mandatory for rows whose every path fails, the same proofs also admit \(d=p\).

The disjointness of sibling histories inside one initial call does not directly extend across initial calls. For example, two rows with the same private pair can report opposite first failures under opposite orders and then reach the same terminal pair. The example establishes that mergers are possible. Their effect on general minimax cost remains open.
