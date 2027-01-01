# A short transcript can leave a linear gap in attainable rank counts

In F280's two known chains write x(t) for the A count after t actions. The surviving paths need not form a lattice. They do have an exact representation by Boolean clauses with at most two literals, which also proves closure under pointwise median.

## Two surviving words

Take chains of length 2k each for k≥2 and w=3k−1. Query (0,2k) and (2k,0). Receive A1 before B(2k) and B1 before A(2k), each at distance at most w. Suppose the last action is A. Then B1 cannot be earlier than k+1, so the first k actions are A. Since A1 is first, the last B must occur by 3k. This requires every action at k+1 through 3k to be B. Thus the only two possible words are

    A^k B^(2k) A^k      B^k A^(2k) B^k.

Both meet the density promise because 2k<w. Both reported distances are w. This generalizes Sol holes281's k=2 counterexample. Rank k has a gap of k−1 missing interior counts. Summing interval lengths over ranks 1 through k alone already gives Ω(k²) probes, although the union of two paths has at most 8k interior vectors in total. A full positive audit needs Ω(k) further probes. Convexifying supports can lose a linear factor when span grows.

## Threshold formula

Use literals X(t,i) for x(t)≥i with the ordered implications X(t,i+1)⇒X(t,i) and constant values for thresholds beyond the domain. Fix endpoints x(0)=0, x(N)=a and require 0≤x(t+1)−x(t)≤1 and 1≤x(t+w)−x(t)≤w−1 for all full windows. A difference bound x(u)≥x(t)+c is exactly all threshold implications X(t,i)⇒X(u,i+c), including i=0. Use the reverse direction for upper bounds. Counts of B are t−x(t), so B_j having occurred by t is the literal ¬X(t,t−j+1).

A passed rank fixes the two boundary thresholds of its count. For a valid inverted pair of different chains with indices i,j require its earlier named action by rank i+j−1. That rank contains exactly one of the two actions or their successors on their respective chains in the sense that exactly one chain has reached its named index. For each t with t+w≤N also require that if the earlier action has occurred by t then the later has occurred by t+w. The earliest applicable t gives the desired upper distance bound, and if the earlier position exceeds N−w the bound is automatic. Check that the named actions really are omitted and included respectively before adding those clauses. The formula therefore characterizes the full transcript exactly in O(N²+Nq) size for q replies. Every clause holds under Boolean majority of three solutions, since two false majorities on its literals would overlap in a violating solution. Pointwise threshold majority gives precisely the median path.

[The implication graph method of Aspvall, Plass and Tarjan](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf) applies once these clauses are supplied. It decides feasibility. The reduction is specific to two known chains, and does not claim a counting algorithm. Next test whether mutual implication of adjacent thresholds exactly detects all holes between attainable extrema.

## Controls

Run python3.13 -B check.py. For sizes (2,2),(2,3),(3,3),(3,4) and all spans 2 through N, take each pair of legal words and retain every shared positive rank and admissible short ordered pair. All these facts are simultaneously reportable. For A_i before B_j query (i−1,j) and reflect for B before A. A conflict on one query would require both first omitted actions to precede the other's last included, impossible. Compare the formula after substituting actual count paths with direct facts on every word. Check medians with the two generating words and each survivor. No holes here. Any gap with two flanking counts would persist under all shared facts of two witnesses, hence these sizes exclude that possibility. Direct enumeration at k=2 through 5 leaves exactly the predicted two words. 325376 units. Inference unknown. Saved e397d65f7ccef57a7f633feb59c58df802c5a49286f294288d813bcec84dd46b, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 189bc5e1c88d488d87801fa3345bcf73b3662edb534427979beea2f1ae3f85ef.
