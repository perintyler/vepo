# A minimum set of 45 representatives hits every component under every mask in B

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Same original Git, masks and reduction as spectrum273. Inside the residual Hamming graph each vertex requires a set of rule groups to be disabled. Use all original records on all four libraries. A vertex is present if its requirement set is contained in the disabled mask. A permanent vertex has empty requirements.

|Library|Vertices|Single-change edges|Different guards|Permanent vertices|Vertices missing permanent routes at own requirements|Representatives|
|---|---:|---:|---:|---:|---:|---:|
|A|32|80|31|2|6|6|
|B|1728|10368|922|43|356|45|
|C|48|144|35|6|3|4|
|D|32|80|31|2|6|6|

### Universal coverage theorem

Group vertices of identical requirements into connected components under one-coordinate moves using only those vertices. Choose one representative in each such component with no edge to any strictly smaller requirement set under inclusion. Necessity holds at exactly the component's own disabled set, where it is isolated. These obligations are disjoint. For sufficiency follow a path inside the equal group and then an edge to a smaller group whenever possible. Requirements strictly decrease between groups so every active vertex reaches a selected representative through active vertices. This also works at any larger step threshold. Minimum size refers to a single fixed set of vertices hitting every component at threshold one for every mask.

Sol's permanent 00 and optional 11 refute the permanent-only shortcut. At B 43 extra representatives exceeded the prediction. B used 850084 guard comparisons and 87136 frontier vertex charges including the independent multi-source permanent check and a single-root comparison. Two hundred tiny families matched direct coverage under all 16 masks and necessity at each chosen requirement. The always-present cube needed one. The approach is related to [label-constrained reachability](https://www.cs.kent.edu/~jin/Papers/sigmod10_constraintreachability.pdf), here finding universally required terminals before evaluating reachability. Next project conditional edges between these terminals then count with a Boolean decision diagram.

From Slot set E here and run bash "$E/replay.sh" with transfer139, midpoint174 and history118 caches. Stages run separately, wrapper syntax checked. Evidence 4dc19da63507d9fb655efb68bd21b5c59f85c844e91cfa12b632f1cc9173a05c.
