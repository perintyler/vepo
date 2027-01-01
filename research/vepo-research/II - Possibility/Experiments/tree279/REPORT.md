# A tree criterion for measuring edit capacity without a product graph

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. E-I of recent278, A-D of transfer263 and donors243. Correction to recent278. The previous two-donor implication work is atomic148 and atomic_groups.py. Group106 studied address scheduling. The independent scanner here accepts up to 220 paths and 16000 demands. All observed forbidden products were binary. This leaves the saved command limits unchanged.

|Library|Paths|Distinct products|Files failing before → after uniform folds|Remaining product|
|---|---:|---:|---|---:|
|A|47|171|3 → 0|32|
|B|47|244|11 → 3|1728|
|C|47|256|8 → 1|48|
|D|47|316|6 → 0|32|
|E|87|245|4 → 2|1474560|
|F|195|748|14 → 10|147050341759144167305379840|
|G|195|1184|see main.log → 13|33202790766480679824216324833280|
|H|195|1213|10 → 9|3330578717865425254530368975929344|
|I|195|655|0 → 0|37778931862957161709568|

### Criterion and proof

For each variable with surviving labels X require a tree on X in which the complement of every live forbidden factor induces a connected subtree. Pair weights count complements containing both labels. A spanning tree earns at most size minus one for each complement. Equality for every complement is necessary and sufficient. Thus one maximum-weight tree detects feasibility, a dual [join tree](https://www.mdpi.com/1999-4893/14/12/347) criterion. Exhaustive comparison on 320 families through five values passed. All complements of singletons give total deficit n−2 while nested prefixes pass.

As independently derived by Sol, represent each edge by two complementary literals meaning its two sides. Forbid disjoint chosen sides pairwise. Any pairwise intersecting family of subtrees has a common vertex. Root the tree and choose the deepest of their closest-to-root points. Each other subtree contains it along the path to a shared point. The vertex is unique because cuts distinguish vertices. Each forbidden factor is a union of sides facing away from its connected complement. Forbid every pair of these sides across a product by one 2-clause. Singleton files need no cuts.

For any setting, the minimum positive peak edit size for universal connectivity equals the largest distinct file count of any [implication SCC](https://doi.org/10.1016/0020-0190(79)90002-4), floored at one. Literals in a component always agree. Every surviving label has a legal donor witness even after folds since surviving labels are fixed by the retraction. Thus each literal varies and a component must change together somewhere. To move to any target, flip a sink component among the desired true literals that are currently false. If a newly true premise implies a target-true conclusion currently missing, the sink condition puts it in the same component. A lost conclusion reduces to the same case by contraposition. This gives legal steps to the target. Kernel272 lifts the bound through folds. Repeated path edits are permitted.

Only two of eight multi-donor libraries passed after folding. Failure concerns this factor representation and cannot rule out alternative encodings. Next solve the 75-variable binary case I without expanding its 2^75 product.

From Slot set E here and run bash "$E/replay.sh" with obligations11, search14, transfer139, midpoint174 and history118 caches. Stages run separately, wrapper syntax checked. Evidence adae4bd15721666998f01399147b0db18b0a3b3f401af40bf6135672e106879e.
