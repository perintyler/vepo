# Exact cost of legality by certifying one side and pricing the remainder

Same private 7a1991c2c54fbef6a113eb261f8f2858eac42e3a556f38c801794e0b277641a7, same nine triples and contracts as toll213. Use the frozen data.log and exact path lookup rejection sets from that study. The following means in raw target bytes are premiums over independent donors. Uniform k-subsets and fair independent inclusion are mathematical controls. Full demand is deterministic.

|Triple|k=1|k=10|Fair|Full|
|---|---:|---:|---:|---:|
|021|266962.75|286030.33|41.37|0|
|604|349801.52|260063.19|29411.84|29379|
|513|27062.02|33426.42|18190.41|18181|
|144|0|270.87|9921.56|21166|
|168|8446.91|32094.53|18364.96|35433|
|192|0|3171.95|6074.58|10239|

120,216,240 have no conflicts in any batch. The toll213 recursive means are superseded. On 604 the old recursion hit 200000 states twice. Here 33732 states including diagnostics, left/right outcome counts 22336 and 10752, 5670 thresholds across eight keys. Charged 7330202 generating function product term slots and 1264099 units of sort budget among other operations. This supports exact inference over 2^466 demands without pricing those demands individually. Parsing and discovery from toll213 are extra, and these are logical counts only.

## Derivation

Always covering the active negative vertices costs a sum of fixed prices times [avoid veto] minus [avoid veto and hits], easily summed by binomial counts. Subtract the possible saving as follows.

For an allowed root domain D test each root i. In batches containing i, guaranteed positives are demands with this hit and no veto in D. Possible negatives must have at least one hit in D and no veto by i. If the minimum cover on these two sets costs the sum of those negatives, then covering every active negative remains optimal in every such batch. Otherwise a cheaper actual cover restricted to guaranteed positives and active negatives, augmented by the missing possible negatives, would contradict the minimum. Remove all such i simultaneously, repeat on remaining D. Sol supplied a general extremal lattice proof. A consistent inclusion-extremal source side avoids the opposing ties problem. Here the direct cost test suffices.

Restrict to D. Separate universal positives adjacent to every remaining negative from exceptional positives. Split roots into left and right with every negative trigger, every exceptional trigger and every veto on the left. Include some more hits on the left for balance. Thus only universal positive demands can be newly activated by the right. If any active negative is omitted from a cover, every active universal positive must be paid. Conversely paying all those positives and a minimum residual cover suffices. Hence saving is the positive part of T minus right cost. T equals total active negative price less the left exceptional graph cover and already active universal price. Right hits to universal demands already hit or vetoed by the left cost zero.

Within each side group equal root signatures, accumulating exact subset multiplicities by truncated generating functions through rank ten and separately at one. Key left outcomes by the overlap mask already hit or vetoed and T. For each distinct overlap mask sort right outcomes by remaining price. Sweep increasing T with prefix counts and price sums. T times count minus price sum gives total savings for compatible right subsets. Multiply by left multiplicities. This adapts [Horowitz and Sahni](https://ecommons.cornell.edu/entities/publication/99202636-b9ee-4c26-b472-37512313c0bb) to shared charges, vetoes and conditional cover optima. The number of overlap masks times right outcomes and each side's activation space can still be exponential.

A lost constant in the nonempty generating function's evaluation at one gave negative results at 192. run.log preserved, fixed214 restores the subtraction and checks total masses. All exact singletons and pairs matched a separate direct signature calculation, including 108345 pairs at 604. The opposing-tie case now passes. All 4288 tiny batches checked by exhaustive ideal choice. From Slot set E here and run bash "$E/replay.sh". Passed including evidence 598025fc8dfb12b3adfa63ba4a53b5efa56a3dcd3283f79a3545a9de7acd2bce. Next compute the cost and probability of conflict at every demand size, with independent rank checks and accounting for integer widths.
