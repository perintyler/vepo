# Exactly when the intersection formula holds

Use EndTrim.Layers.Window for the two binary menus of ONE.md. The middle has length p, marker count D, half-deficit q>0 and common width P=max(0,p−q). Indices start at zero. The endpoints are shifts 0,q. Shift i shortens 2i left pads and 2q−2i right pads, exhausting the deficit. Each middle A therefore emits 00. A B can vary only its second bit.

## Always valid

At shift i, a cell x in the common window has its variable bit at 4q+2x+1. Its middle site is x+i. For any list of interior shifts include both endpoints. The number of distinct words admitting all those explanations is exactly 2^f, where f counts x in [0,P) such that every selected x+i is B. This includes an empty common window and repeated shifts. Theorems mass, sharedSlot and freeCount derive this from actual emissions and distinct outputs.

## Local hypotheses

For the tighter result, require Counts. Theorem localLaw gives an equivalent pair of checks.

1. Every marker lies at an index in [q,P).
2. For every d from 1 through q, exactly K marker pairs have positive gap d when the predicate A d holds and zero otherwise. Here A is the allowed-distance predicate. Use the predicate from GRAPH.md for the graph application.

Guards for comparing different kinds of explanations are separate.

## Two exact criteria

Choose any j interior positions in increasing order, 0≤j≤n+1. Put k=j+2. Write e for the number of allowed pairs among the k shifts including both endpoints, counting pairs with equal distances separately. Write C for the distinct intersection count.

* exactLayersLaw says that C·2^(kD)=2^(P+Ke) for **all** these choices exactly when no marker triple spans at most q if n>0. For n=0 forbid only span exactly q.
* criterion says the Model of LAYERS.md holds exactly when the same triple test passes **and** P≥(min(n+1,q−1)+2)D. In that model the exponent is max(0,P−kD)+Ke. Subtraction in natural numbers occurs before adding the pair correction. At or above the width threshold the two equations agree.

To see why triples are decisive, truncate inclusion–exclusion at pairs on translated marker sets. The theorem sharp gives equality precisely when the first omitted layer is empty. For a violating triple a<b<c use shifts 0,b−a,c−a and include q. The cell a is in range by centering. This witness uses only one or two interior shifts.

## Examples

With q=2, p=18 and markers 2,3,4,6, both distances 1 and 2 occur twice. At shifts 0,1,2 the common width is 16 and seven cells are blocked. There are 512 words. The pair formula predicts 1,024. With q=4, p=16 and markers 4,5,7, each of distances 1,2,3 occurs once. This shorter triple is invisible at n=0 and detected at n=1.

The width restriction can also fail alone. For q=1, p=4 and markers 1,2 the sole gap occurs once and the endpoints allow one word. The cleared equation reads 1·16=16, while the natural exponent predicts two words.

    python3.13 -B research/lean/window_controls.py

These are results for intersections of all-long even shifts. A proof using them for a full decoder also needs the phase and arithmetic conditions in LAYERS.md.
