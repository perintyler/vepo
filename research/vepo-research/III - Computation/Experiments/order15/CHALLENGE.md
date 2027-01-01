2026-12-19T09:52:36Z
# Capacity certificates from a fixed size order

Let \(A,B\) be the adjacent boundary sets, \(A\cap B\) the survivors, and \(M\subseteq A\cup B\) the intervals in one color at the union cut. The following condition uses only the local size order, the fixed-zero padding, and the two boundary byte inequalities. Every real interval carries one fixed size, including a survivor counted in both boundary inequalities.

Write the real union in increasing size order \(u_1,\ldots,u_n\). For \(X=A,B,M\) let \(q_X(j)=|X\cap\{u_j,\ldots,u_n\}|\). If some real sizes are known to equal zero, omit that initial block as well. If an equality between sizes is imposed, use only suffixes beginning at equality-block boundaries. An order used to break ties need not impose any equality.

For a common byte cap \(C>0\), the color is byte-safe for every compatible size vector if and only if there is a single \(λ\in[0,1]\) satisfying
\[
q_M(j)\le \lambda q_A(j)+(1-\lambda)q_B(j)\qquad\text{for every }j.
\]
The color is also entry-safe at the union if \(|M|\) after removing padding is at most four. A bound of \(4-t\) on changed real intervals, where \(t\) is the total number of survivors, suffices but can omit feasible colors. The exact allowance is four minus the real survivors belonging to that color.

To prove the byte condition, write \(x(u_i)=\sum_{j\le i}d_j\) with \(d_j\ge0\). Each total size is then \(q_X\cdot d\). The dual of maximizing \(q_M\cdot d\) subject to \(q_A\cdot d,q_B\cdot d\le C\) minimizes \(C(\alpha+\beta)\) over nonnegative multipliers with \(q_M\le\alpha q_A+\beta q_B\). The primal is feasible and bounded since \(M\subseteq A\cup B\). Strong duality shows that safety is equivalent to a certificate with \(\alpha+\beta\le1\). Increasing either coefficient to make the sum one preserves all inequalities. A failed certificate therefore gives a compatible size vector over cap. If the compatible orders include strict inequalities and the strict system is feasible, any violating vector can be mixed with a strict feasible vector by an arbitrarily small amount to obtain a strict witness. With common cap zero all union sizes are zero. For boundary caps \(C_A,C_B\) and target cap \(C_*\), the exact dual condition is \(\alpha C_A+\beta C_B\le C_*\), with the same nonnegative multipliers and suffix inequalities.

The linear criterion quantifies over real-valued sizes. If byte sizes must be integers and the numerical caps are fixed, the exact criterion is the same suffix-increment maximization with \(d_j\in\mathbb Z_{\ge0}\), accepting when its value is at most the target cap. Strict comparisons impose a lower bound of one on the corresponding increments. This is a finite test because each increment has a positive coefficient in at least one boundary constraint. The convex certificate remains sufficient but need not be necessary. For common cap one, take \(A=\{a_1,a_2,a_3\}\), \(B=\{b_1,b_2\}\), weak order \(a_1\le a_2\le a_3\le b_1\le b_2\), and \(M=\{a_1,a_2,b_1\}\). Every compatible integer vector forces those three selected entries to zero. The real vector with the three \(a\)'s of size \(1/3\) and the two \(b\)'s of size \(1/2\) violates the cap by \(1/6\).

If the interleaving is unspecified and the known comparisons form only a partial order, use every upward-closed set of its positive-eligible entries in place of the suffixes. Any nonnegative size vector satisfying the comparisons is a nonnegative sum of indicators of such sets, by decomposing it at its distinct positive levels. Every such indicator also satisfies the comparisons. The same dual argument on those generators gives the exact test with a common pair of multipliers. Alternatively, if the transition chooses and exposes a full interleaving before updating its family, the suffix test applies to that action.

## Strict gain over replacement

Take disjoint four-entry boundaries in the fixed increasing order
\[
a_1<a_2<b_1<b_2<b_3<b_4<a_3<a_4.
\]
Let \(A\) contain the (a)'s, \(B\) the (b)'s and \(M=\{b_1,b_2,a_3\}\). The half-and-half certificate holds on all suffixes. Within each consecutive pair in the displayed order, \(M\) takes at most one item and takes the lighter one whenever it takes an item. Every suffix therefore contains at most half of its entries in \(M\). Direct replacement into \(A\) fails at the suffix beginning with \(b_1\), where \(M\) has three entries and \(A\) has two. Direct replacement into \(B\) fails at the suffix beginning with \(a_3\), where \(M\) has one entry and \(B\) has zero. For a single boundary the suffix inequalities are equivalent to matching each selected item to a distinct boundary item at least as heavy, by matching in descending order. Thus the mixture strictly enlarges the eligible color subsets even with four-entry boundaries, no padding and a strict order.

## Sorted-survivor transitions

Choose a fixed total tie-break for real identities and order boundary rows by size and that tie-break. Pad every boundary to four with distinct temporary zero rows, ordered first, marked as padding, and treated as retiring or starting on each transition. Starting from an empty real boundary, initialize the family with all two-color assignments of its four padding rows, modulo a common color permutation.

A transition specifies the surviving old row positions, their new positions, the new padding count, and a total order of the union whose restrictions agree with the old and new row orders. Pair the surviving real rows in their common relative order. Each real history supplies such an action, since a survivor keeps its size and tie-break. Enumerate the two-color assignments on starting rows while copying those of survivors, and retain an extension when each color satisfies the chosen union rule. Padding colors are assigned for the bookkeeping but contribute neither bytes nor real entries. Every live set in the revision lies inside the union because an interval cannot both start and finish within a single revision in this model. Union safety consequently implies event safety.

A state records the padding count and the whole reachable family of boundary colorings with row order fixed. Quotient only by a common permutation of the five colors, which respects every extension test and can rename an entire prefix. The transition maps a family to the union of its allowed successors. Induction gives precisely the reachable family for each encoded history and chosen rule. There are finitely many actions and families since the old, new, and union widths are bounded by four, four, and eight. A finite closure avoiding the empty family therefore proves that the rule suffices for every real history. Abstract histories can fail to admit globally consistent numerical sizes, and a reachable empty family alone only refutes universality of the tested abstraction. No closure was evaluated here.

Logical cost was two document reads, one paper proof, one four-entry example and zero enumerated transition pairs or antichain states.
