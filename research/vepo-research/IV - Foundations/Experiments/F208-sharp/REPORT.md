# A binary depth lower bound and the first sixteen sharp cases

In exact deterministic cell-query recovery of one hidden permutation let B=binom(n,2) and let E be the worst work minus B. With R batches,

    E=0 implies n≤2^R,
    generally n≤12·2^R·(floor(sqrt(2E))+1).

The exact lower depth ceil(log₂ n) is attainable for n through 16. The F207 method can fall short already at n=8. The positive results through sixteen use unrestricted batches. They establish no general upper bound beyond F206.

## Why distance doubles

Take F205's zero-when-possible transcript. In the final topological order every lower cell must be queried. For completeness, the zero answers leave all other affirmative answers implied. Exactness leaves a unique permutation. Orient off-matching cells not eliminated by zeros from the row to the row holding the column. A cycle would give another feasible permutation. Number rows and their corresponding columns in topological order. This is the serial adversary of [Mande, Sanyal and Zamaraev](https://arxiv.org/abs/2507.03151).

Suppose E=0. The path asks exactly the lower triangle. At batch t any newly asked (i,j) with i>j can be fixed as a hit by transposing positions i and j in the final permutation. Its reverse was never asked. So all earlier answers survive. The identical batch is paid for. Starting with this batch, use the zero adversary on the n−1 free rows and columns, counting all earlier queries inside that square. This costs at least binom(n−1,2) inside. Hence the sum of the queried row and column degrees through t at this cell is at most n, counting the intersection twice.

Let D_t be the greatest distance i−j still unasked below the diagonal after t waves, or zero. Every row and column has at most D_t such cells. Thus the degree sum at the new cell is at least n+i−j−1−2D_t. It follows D_(t−1)≤2D_t+1. As D_R=0, n−1=D_0≤2^R−1. This argument uses the zero adversary on a suitably chosen branch. Arbitrary transcripts can cost much less.

## With slack

Set L=floor(sqrt(2E))+1. Mark a lower pair exceptional if the reverse was ever asked on the reference path. At most E such pairs exist. Initially discard all indices incident to more than L exceptional pairs, at most 2E/L≤L indices.

Process batches backwards. In a batch consider newly asked nonexceptional cells with cumulative degree sum at least n+L. A matching of L such pairs with all 2L indices distinct is impossible. Indeed transpose those pairs to fix L hits simultaneously. Continue the zero adversary as above. The cost including the union of the fixed rows and columns is at least binom(n−L,2)+L(n+L)−L²=B+L(L+1)/2>B+E. Thus discarding endpoints of a maximal matching removes all these cells at a cost of at most 2L further indices each batch.

Define D_t after processing batches R down through t+1 to count maximum original distance of remaining unasked nonexceptional lower cells whose endpoints have survived. Each surviving row or column can have at most D_t+(2+2(R−t))L unasked lower entries, counting exceptions and discarded indices. All newly asked cells still retained after processing batch t have cumulative degree sum less than n+L. Consequently

    D_(t−1)≤2D_t+(5+4(R−t))L,
    D_0≤9·2^R L

by summing the geometric series. Among the final surviving indices at most L of the partners of the smallest one are exceptional. Hence n≤D_0+1+L+(1+2R)L≤12·2^R L for R≥1, including the empty survivor case. R=0 is trivial. This improves the base in F205.

## Reaching the bound on small boards

The compatible-cut family of F206 cannot always attain the exact depth. Sol exact_wave supplied this obstruction. Along a no-hit branch any available complete interval must be split into singletons. Each wave can split such a block at most once. Thus the first cut for n=8 must be at four. Three hits across it leave two overlapping complete four-blocks [1,4] and [2,5]. Each needs an exact bisection in wave two to have a chance of finishing on no hits. Both would span cell (4,1), prohibited by compatibility. Run first.py with the Slot's research/foundations on PYTHONPATH for a concrete F207 example.

There is work left over after multiple hits. In that difficult branch, ask the entire lower-left three by three square of the five remaining positions, excluding the already known (5,1). These eight questions require at least one hit by the pigeonhole principle. More generally use the following deadline rule.

Keep ordered active rows and columns with excluded prefixes m as in F206. Use a first cut after floor(n/2), except use n−8 for n=9,10,11. For each later wave let d be two to the power of the number of waves still to follow. Put f(t)=number of active rows with m_i<t. For each row i extend through the greater of its existing prefix and the least integer t≥max(0,i−d) with f(t)≤t+d. Query every extension, retire all hits and compress. For d=1, if the maximum gap is at most two one can just inspect the remaining lower cells. This gives the correct assignment since an unhit row with earlier rows deleted loses at least as many prefix columns as earlier rows, and in a width-two board the only lower cells are adjacent. More directly the remaining adjacent cells span compatible cuts and the potential drops to zero by F206.

For the general rule the new maximum gap is at most d. If the prefix increases to t, each later hit taking a column through t is among the first f(t) rows. Earlier hit rows consume columns through t and cancel in the compression. Thus the row's new gap is at most max(i,f(t))−t≤d. If the old prefix was already at least i−d and is kept, later hits cannot use any columns in that prefix. This proves recovery. It does not guarantee the work cap.

Run solve.py on Python 3.13 with -B to check all permutations through eight. For larger cases frontier.py groups identical old and new row prefixes, and groups columns between consecutive distinct breakpoints of those prefixes. For every row group enumerate the numbers of hits in each newly inspected column group subject to both group capacities. All allocations are realized by disjoint edges within the complete queried rectangles. Translate the surviving prefix lengths by the remaining column group sizes. Retain exactly feasible states by m_i<i, necessary by Hall on suffixes and sufficient by the diagonal. Memoize worst cost on these states. At the last wave d=1 use H. The first cut's hit count k leaves h rows with prefix zero and n−h−k with prefix h−k where h is the cut. This exhausts first replies up to symmetry.

Balanced first cuts exceed budget by 1,3,1 at n=9,10,11 but attain it for 12 through 16. Run adjust.py for the skew first cuts, which attain it for 9 through 11. A balanced attempt at n=20 exceeds budget by 18. The next n=24 attempt hit the guard, wrapped as a RuntimeError by the generator, with no conclusion. No general optimality claimed for the deadline rule. Together 2593+46233+525000+1499 guarded states or cases. Inference unknown.

Saved 2e5cf1691e5722492ba25175913d698c0608424a649b5af195c7125305d4adf0, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest fd4b06af48694fa687b56b40ea3597975e47444712b000c7546338a1bbfa4e6a.

Next seek a general credit invariant or bypass the specific schedule. How close can the exponential lower and upper constants get?
