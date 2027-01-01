# Price and probability of conflict at every demand size

Same private 7a1991c2c54fbef6a113eb261f8f2858eac42e3a556f38c801794e0b277641a7, nine triples from toll213/data.log with IDs rooted at d6036f206787580a4b0f6d8548b43e1579589ecf. Uniform batches by size. Prices count positive lengths of whole target files temporarily overlaid to answer syntax traces while retaining a lexically legal base. The premium is the exact difference against freely choosing an endpoint version independently per file. All rank totals for premium, number of positive premiums, independent price and two fixed prices respectively are in main.log. No compression, elapsed cost or behavioral claim.

|Case|Roots|Size of maximum mean premium|Mean bytes there|Independent mean there|Sizes with unavoidable premium|
|---|---:|---:|---:|---:|---|
|021|777|3|319690.33|753698.47|none|
|604|466|2|419222.65|357072.97|124–466|
|513|480|4|35587.06|416632.81|129–480|
|144|162|162|21166|532813|162|
|168|122|122|35433|261096|122|
|192|99|99|10239|192533|99|

Other three cases have zero premium. Both interior predictions passed. 021 reaches its maximum probability 0.943212 at three and becomes impossible above 764. Its fair-subset conflict probability rounds to 0.00012207. For 604 and 513 the fair probabilities round to one, with nonzero exact complements in tiny.log. Large batches can force many local corrections regardless of base, eliminating much of the premium while still requiring a few conflicting files. At 604 size two the legal adaptive solution saves 56349.54 bytes against the better fixed endpoint in expectation.

## Computation

Start with the all-negative price in extremes214. The number of batches with some active negative is the initial upper bound on conflicts. To count it, form the product over negative vertices of one minus the activation indicator, then complement. Each activation is avoidance of its veto set minus avoidance of both veto and hit sets. Products of avoidance indicators take unions. Collect terms and turn a forbidden union of size r into rank polynomial (1+x)^(n−r). Exponential growth in the number of negatives remains possible.

All reductions outside D in extremes214 pay the full price of active negatives, so they have no false positives. Inside D with negative price W>0, the threshold T can equal W only when both exceptional cost and left universal spend vanish. In this case and only this case right cost zero gives a false positive. Subtract the product of left and right multiplicities under these tests. Use the previous threshold sum unchanged for the mean.

For d residual roots and total demand vertex weight L, evaluation at B=2^(d+bitlength(1+L)) implements [Kronecker substitution](https://arxiv.org/pdf/0712.4046). Each degree coefficient of the final correction is nonnegative and at most max(1,L) times its rank count because each batch has a unique split. This fits strictly below B. As Sol stressed, decode bounded final values only. Rank multiplications use exact integers. The ordinary full-domain binomial calculations remain separate. On 604, 33744 states, 147960 charged product units and 18522-bit packing bound. Largest bound 28998 bits. A product unit is neither a machine operation nor a timing estimate. Finite limits in bounds.md.

Compared ranks zero through ten and sum over all ranks against extremes214, singleton, co-singleton, full and empty direct values and conflict counts, both endpoint upper bounds on every rank, and every coefficient on 3252 tiny batches checked by exhaustive legal assignment. From Slot set E here and use bash "$E/replay.sh". Passed including evidence 234e3aa34a843e94d119c9259aa0554f850f682c2dc02208f9c1d8c2d5beb6ea. Next measure the value of knowing the actual batch against the optimal single base chosen from its size.
