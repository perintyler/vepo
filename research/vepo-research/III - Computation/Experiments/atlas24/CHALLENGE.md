# Independent challenge for atlas24

Let the domain be all n-bit vectors. A query returns the exact cell containing the queried vector and that cell's label. Cells are nonempty disjoint subcubes forming a partition. Write S_t for the sum of the numbers of fixed coordinates in the first t returned cells. The ordering of replies and the labels may be adversarial.

## Exact enumeration with sparse per-witness work

Maintain the covered volume as an integer, adding 2^(n−d) for each new cell with d fixed coordinates. If it equals 2^n, finish. Otherwise build an uncovered witness from left to right. For the current prefix p, let a surviving cell's weight be the number of full vectors it covers in p's cylinder. Initially this weight is 2^(n−d). Maintain the sum W of the surviving weights. For coordinate i, use incidence lists to find the live cells fixing i, and sum their weights into W_0 and W_1 by fixed bit. The total covered volumes in the two children are

    C_0 = W_0 + (W − W_0 − W_1)/2
    C_1 = W_1 + (W − W_0 − W_1)/2.

The halved term is even because every cell counted in it leaves i free. Each child has capacity 2^(n−i) when coordinates are numbered from one. Disjointness makes the C_b exact and makes a child with positive missing volume exist whenever the parent has positive missing volume. Choose such a child. Discard the live cells fixing i to the other bit. Set W to the chosen C_b. At depth n the chosen vector has zero covered volume and is therefore a new query.

A surviving cell's weight at depth i is 2^(n−i−r), where r is the number of its fixed coordinates still ahead. Store its cube size and decrement r when retaining a fixed-bit match. Free coordinates require no per-cell update. Build or append to the incidence lists as replies arrive. Each witness scans at most S_t list entries after t replies, plus O(n+t) work for the prefix and per-cell state. Thus the scheduling upper bound is O(sum over 0 ≤ t < k of (n+t+S_t)) elementary operations on indices or integers of at most n+1 bits. A coarse bound is O((n+1) times that sum) bit operations for the volume arithmetic, with coordinate parsing and index costs separate. This is polynomial, and its quadratic dependence on k can remain even with small cell descriptions. It does not establish a near-linear total bound. A lazy incidence implementation still has to justify which entries it avoids revisiting across oracle rounds.

This algorithm makes exactly k queries. A cell without a query could have its label changed independently without changing any reply, so exact reconstruction under arbitrary labels needs at least one query in each cell. This argument also rules out worst-case shortcuts for verdict-only output when the verdict alphabet has at least two choices and labels are unconstrained. It does not apply to a known constant verdict, or to a promise that determines unseen verdicts from observed ones. Termination uses coverage, so it needs no unsuccessful extra oracle call. Oracle latency and acquisition cost are outside this argument.

## A representation obstruction under fixed coordinate order

Take m = 2^q data bits x_0 through x_(m−1), and q selector bits encoding j. For each j and b in {0,1}, define a cell by fixing the selector to j and x_j to b. The cells partition the domain and verdict b is enough to expose the obstruction. There are 2m cells and 2m(q+1) literal occurrences. A list of unordered masks provides an exact dispatch map in that space, with a direct scan taking at most that many literal comparisons per lookup.

Consider instead a compiled ordered binary decision diagram required to respect the ambient order with every data bit before every selector bit. After fixing the data vector x, the residual function of the selector is j ↦ x_j. All 2^m such residual functions are distinct. Therefore their diagram states at the data/selector cut must be distinct, including possible terminal states. Even if edges can skip variables, evaluating the assigned data bits stops at a well-defined node or terminal at the cut. Two data assignments reaching the same state would have equal residual functions. A fully materialized diagram has at least 2^m states, so its reconstruction cost is exponential in the number of cells even with just two verdicts.

The order requirement is decisive. With selectors first there is a selector tree followed by the single selected data test. This construction places no exponential lower bound on unordered enumeration, flexible-order compilation, or lookup in a mask list. In particular, the ambient order of inputs should not silently become an output representation requirement. Oracle-call optimality and exact dispatch compilation need separate statements of cost and representation.

## Why disjointness must be supplied or checked

For n=2, the masks x_0=0 and x_1=0 have summed volume four and union volume three. The first mask could be observed at 00 and the second at 10, so choosing each query outside all prior masks does not itself detect the overlap. A direct check for disjointness of two subcubes asks whether they fix some shared coordinate to opposite bits. Pairwise validation can cost quadratic in the number of replies. That cost is outside the promised-disjoint scheduling bound.

Even if a static family of overlapping masks is fully supplied, finding an uncovered vector for an arbitrary such family is general CNF satisfiability. In one direction, each clause contributes its falsifying subcube, and being uncovered means satisfying all clauses. In the other, negating each cube's conjunction yields a clause. This equivalence concerns general overlapping covers. If conservative masks have additional promises, those promises need their own algorithm or hardness argument. Conservative masks may also conceal distinct true cells, so even a correct union-volume calculation does not establish that all true labels have been observed.

## Scope and costs

Each explicit dense query writes n bits. A mask-list output can reuse the replies or write the full masks, labels and any required provenance. Literal counts omit coordinate encoding, label payloads and provenance payloads. Distinct revision identities are not interchangeable merely because they have the same verdict. Opaque labels can be carried as returned without affecting the counting argument. A fast arbitrary-order lookup structure, its compilation cost, and a general near-linear online scheduler remain open here.

Paper derivation only. No executable checks, benchmarks, literature search, native transfer or oracle measurements were performed. Acquisition, emission and lookup wall times, model inference counts, and monetary costs are unknown.
