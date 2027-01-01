# Exact page cost of a deadline

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 690584b6cf9f48d261fe12572211ce6bc97a26e612743e8d1e15d02c95b5d008.

One chain of n pairs, flag A_i=B_j=1 with i≥j. Arbitrary raw-bit partition into pages of capacity b, no replication. A deterministic decision tree commits all page purchases in each of r waves before replies. Define M=ceil(n/b), P=ceil(2n/b), g=P−M. The optimal worst page price over all layouts and policies is

    M + ceil(g/(2r−1)).

A minimum-storage layout works for every deadline. For n=11,b=3 the prices are 8,6,5 for one through three waves. Both dividing the two-wave bit price by capacity and imposing the unlimited-feedback page bound would allow five in two waves. The extra page comes from requiring entire preassigned pages in a [node-query problem](https://arxiv.org/pdf/1510.08267).

## A page accounting argument

Fix a layout and price Q. Follow the zero transcript. Every diagonal is touched. For every page skipped on this path, all its sites' diagonal partners must be bought strictly before the final wave. Otherwise a diagonal with neither endpoint observed before that wave could be made decisive in either coordinate. Charge each skipped page to the last wave h when any of its partners was bought, and the side of one such partner, breaking ties arbitrarily.

For a group of c pages charged to wave h and side A, mark all A sites purchased at h on the zero transcript, leaving all else zero. This is a safe input, with identical purchases through h. Each charged page must now be read to check the partner of an A mark. All diagonals incident to those c pages have already been touched through h. Hence the pages outside that group must themselves touch every diagonal by the end of this run. They number at least M. Thus c≤Q−M, and similarly for B. The layout has at least P pages, giving P≤Q+2(r−1)(Q−M). The lower bound holds for every bipartite hazard graph containing the matching.

## Layout and strategy

If P=2M use g=M ordered chunks of at most b indices each, each side stored separately. Otherwise g=M−1. Use g full chunks and put both sides of the remaining n−gb indices in one shared page between the first floor(g/2) chunks and the rest. This page fits by definition of P. Buy it in the first wave if present.

Let k=ceil(g/(2r−1)). On a live interval of m≤k separate chunks read both sides and finish. Otherwise buy A on the highest l=min(k,floor(m/2)) chunks and B on the lowest l. If both show marks a hazard is witnessed. If only one hits, the extremal mark dominates all unqueried sites on its side including any relevant shared middle sites. Buy the opposite side of the remaining m−l chunks in the next wave. When neither hits remove both tested ends. Their untested partners are irrelevant even to the shared middle, which remains between the ends throughout. At termination include the observed middle bits in the decision. If a single full chunk remains, read both of its pages. When g=0 the shared page suffices.

Every nonterminal miss spends one page per removed chunk. A hit adds at most k above that accounting, and the final full scan also adds at most k. Each continuing miss removes 2k or leaves at most one, so at most r waves suffice. This attains the formula without mixing the opposite sides outside the possible single shared page.

## Replay and challenge

Python3.13.12 -B offline.py reproduces first.txt, 1265900 units inclusive. Exhaust all pairs of mark extrema over 300 shapes including absence, verify physical purchases, round caps and full zero coverage on safe answers. Directly optimize all first choices and replies for the 105 full pair layouts of n=4. Four have two-wave depth three, refuting Sol's proposed minimum four. The initial error kept vertices next to forced zeros relevant, see review.md. Inference unknown. Next test whether the page accounting and the independent-chain lower bound combine additively under deadlines.
