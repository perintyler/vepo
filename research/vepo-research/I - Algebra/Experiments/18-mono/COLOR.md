# Even a binary ancestor observer can require N^{Θ(N)} inputs

Finite unit parent DAGs with N old vertices in total, a common visible old interface I, a strict ID order, binary colors, and arbitrary finite appended vertices. An append names any subset of visible parents, including none. Appended IDs are fresh and larger than all old IDs. Only interface and appended IDs can be queried. For a word of at least two visible vertices, repetitions allowed, return the color of the common ancestor minimizing total shortest distance and then ID. Zero distance to self. Missing is a distinct result. No direct maximal-ID, provider or path observations. Integer labels stand for order and do not model content-address generation.

**Theorem.** Equivalence after every permitted continuation is decidable in polynomial time. Nevertheless the maximum, over inequivalent pairs, of the least distinguishing query arity is 2^Θ(N log N). This counts occurrences even when a query is written using run lengths. The continued graph and number of append operations have no fixed bound.

## First compare costs

Check whether the minima of the two old summed-distance functions agree on all pure nonnegative integer multiplicities over I. For a discrepancy guess one finite old candidate in one graph that strictly beats all candidates in the other. No need to certify its optimality on its own side. Include both directions. Inaccessible vertices cost infinity. A successful discrepancy makes a color witness even if the minima have identical colors. Give each occurrence a distinct fresh child with an edge to its old input and a private route to a new common root. Give one such route extra length equal to the smaller pure score. Choose a root of opposite color to the cheaper winner. All old costs increase by arity. The root ties the smaller score and loses that tie, and wins in the other graph. The larger score may be infinite.

If pure scores agree then so do all future best-old costs, by splitting a path at its first entry into I and minimizing over the independently chosen entries. A purely fresh common candidate has the same cost and color on both sides, and loses every old tie. Missing agrees. Therefore a distinction can only be a color difference between two old winners.

## Two entrances suffice

Guess these two old winners of different colors. For each occurrence keep one shortest first-entry route for each winner. Deleting other options preserves each winning cost and cannot improve any competitor. Subtract the minimum entrance fee in a row, a constant for every finite candidate. Each resulting row is one entrance i or two entrances i,j with relative fees 0 and δ≥0. Realize it with one new private source and private chains of lengths 1 and 1+δ. All sources distinct even for repeated rows, so there is no common fresh vertex. Unreachable candidates stay ineligible. The two-entrance construction is used only after comparing pure costs.

Let D be the largest finite old distance from I. Enumerate oriented pairs with integer gaps up to D. At δ=D+e a vertex reachable through i always takes that route, allowing ties. A vertex reachable only through j adds e to the finite base cost. Others stay unreachable. A tail type thus uses a count x and a nonnegative total extra fee z. Put all z on one copy when x>0. With x=0 require z=0. There are O(|I|²(D+1)) types. Pure score separation uses singleton types only.

## Greatest support

Keep only types finite at every selected candidate. On the provisional support, enforce each selected candidate against every relevant competitor finite on the whole support. Use margin one for strict comparisons (an earlier ID defeats a tie, or testing a strict score advantage) and zero otherwise. Coefficients of counts are differences of base costs. Coefficients of excess fees are differences of zero-one tail slopes. Require nonnegative variables and total count at least two. For now allow positive z with zero x. An infeasible relaxation rules out every subset, since a smaller support can only add competitors.

Maximize the sum of auxiliary indicators in [0,1], each bounded above by its count. Every count that can be positive can reach one by scaling. Adding witnesses and scaling satisfies all such bounds simultaneously because the original inequalities have homogeneous left sides and nonnegative thresholds. Hence each indicator in an optimum is zero or one, with zeros exactly the forced-zero counts. Remove those types and their fee variables, recompute competitors and repeat. There are at most as many removals as types. At stability all retained counts are positive, so all omitted competitors are truly unavailable. Clear rational denominators to obtain actual counts and integer extras, preserving all comparisons. This handles changes in reachability without enumerating supports. Use [polynomial-time rational linear programming](https://www.sciencedirect.com/science/article/pii/0196677480900024) for the complexity bound. The test implementation uses Z3 on rational constraints and makes no worst-case claim for its solver.

## Upper bound on witness size

Fix a feasible nonempty support. By scaling insist on every count at least one. Substitute x=1+y and use nonnegative variables for y, fees and ordinary slacks. Only O(N) winner comparisons and one arity row remain. Coefficients are polynomially bounded, including the right sides after subtracting the sum over polynomially many types. A basic feasible solution has a basis of order O(N). Cramer's rule and the determinant bound by the product of column norms give one common denominator and numerators bounded by N^O(N). Restore the ones, clear denominators and sum counts. This also bounds total extra lengths and the root probe's extra fee to the same order. This is an existence bound. A particular optimization solver need not return a smallest witness.

## Lower bound for arbitrary continuations

Use k exposed tips and k+1 sink candidates. Only the color of u differs. All rivals v_i precede u. Tip j is at distance m from u and from every rival except that d(j,v_j)=m+1 and d(j,v_{j−1})=1 when j>1. No internal node is common to all tips.

For any query revealing the changed color, u wins. Choose a first tip on a shortest route to u per occurrence and call their counts x_1,…,x_k. Each rival can follow the same entrances, possibly doing even better. Losing ties forces x_k≥1 and x_i≥1+(m−1)x_{i+1}. The least positive solution at equality is attained by the corresponding pure word. In particular the bound survives any number of earlier appends and simultaneous parent choices.

For each index bit and orientation, share a length-m route from all tips with that bit to all rivals with the opposite bit. Use two proper groups of tips with separate length-(m+1) default routes to all rivals and separate length-m routes to u. Add the specified immediate predecessor edges. Every internal route belongs to a proper subset, and all target sinks have no outgoing edges. This realizes exactly the distances with O(k+m log k) old vertices per graph. Take m=max(3,floor(k/ceil(log₂ k))). The count at the first tip alone grows at least as (m−1)^(k−1), giving the matching lower bound. Unused isolated vertices allow padding. Edges cost O(k log k) in this construction. The vertex-count statement does not claim the same exponent in serialized input bits.

## Running the research implementation

Use Python 3.13 with assertions and Z3 4.15.4 on PATH. From this directory run

    python3.13 -B test_ancestor_color.py -v

Call distinguish with an Oracle, two World objects and the visible interface. Always close the oracle in a finally block. The result is a compressed witness or None for equivalence. Errors including budget exhaustion give no verdict. The research code trusts the external solver and the graph model. Do not expand large witnesses. The independent explicit replay in tests is only for tiny fixtures. No command changes live graph storage, hash generation, native merge decisions or visibility.
