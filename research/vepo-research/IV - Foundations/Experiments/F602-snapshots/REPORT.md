# A sharp frontier for comparisons and distinct snapshots

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4928d0eb698cf4d90847d348a5df20ad53dd1f41e1df908c0815a60a62c25b2e.

Consider a single unknown change between successive versions. A comparison reports whether the two snapshots are different for this observation. The observation is constant before and after, with two distinct values. Thus comparing versions i,j for i<j tests whether the change has zero-based transition index in [i,j). This is a different interface from the absolute good/bad labels of [git bisect](https://git-scm.com/docs/git-bisect/). It models a bounded-span comparison service releasing difference flags only. Count at most B comparisons and E distinct endpoints per wave, even if earlier waves used the same endpoints. Each comparison spans ≤L transitions. No working-tree mutations or native cost inference.

Given suffix capacity C, let b=min(B,E−1), k=min(b−1,E−1−b), h=floor(b/2). For B≥1,E≥2 the exact new capacity is

    C + b t + min(k,h) a + max(0,k−h) x
    t=min(C,L), a=min(C,L−t), x=min(C,L−t−a).

Take F599's layout, keeping at most k overlaps in odd-edge-first order. Each positive overlap uses one extra boundary over b+1. All answer blocks are contiguous, so composition and truncation are feasible. Compression of a candidate subsequence maps every endpoint to a rank boundary. This preserves comparisons, never increases span or endpoint count and proves the same suffix class limit C for the upper.

There are at most E−1 nonempty patterns, also at most 2B−1. Each occupies ≤C positions. If B≥E−1 the first bound alone suffices as each pattern occupies ≤L too. Else assign every nonsingleton pattern to one of the at most h intervals covering all its positions by the greedy argument of F599. Indeed for any representative point the selected interval there belongs to that pattern. Assign each singleton pattern to its interval. As Sol observed in a special case, an interval assigned j patterns contributes at most min(jC,L). Think of the successive increments of this function as credits. For L≤3C, first credits t occur on ≤b intervals, and any further credits only on ≤h intervals. These are a and x, in decreasing order, with a global limit b+k on the number of credits. This proves the formula. For L>3C simply use the number of patterns times C. Example B=4,E=6,L=3,C=2 allows 11 transitions. Taking just the minimum of E C and the F599 bound would predict 12.

Sol also distinguished an exact-use constraint. With B=8,E=16,L=3,C=2 capacity under budgets is 22. Reaching it requires 16 private positions and four double hits by total length and singleton limits. Each interval then has one overlap, forming four disjoint pairs. If all 16 endpoints must differ, gaps between successive pairs need three empty positions, impossible. Exactly 21 works via one four-test chain and two pairs.

Python3.13.12 -B offline.py rules out one extra position by exhaustive search at 112 small settings, verifies designs on a larger grid and checks the exact-use example. 1373132 inclusive units. Inference unknown. Next build a bounded immutable snapshot planner and test the single-change assumption on saved history.
