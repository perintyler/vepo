# Optimal deterministic work in logarithmic feedback depth

One fault per row and column, all margins trusted. A question reads one chosen file's fault bit. Branches may depend on all previous batches. For exact deterministic recovery of the entire n by n board, the minimum worst-case number of questions is binom(n,2). The minimum depth attaining this optimum is Θ(log n). For fixed R≥2 and n large the fractional excess over the serial budget decays exponentially in R up to constants in the exponent. This resolves the scaling question left by F204–205.

The serial optimum and adversary are from [Mande, Sanyal and Zamaraev](https://arxiv.org/abs/2507.03151). [Learning a hidden matching](https://sites.bu.edu/phenogeno/files/2014/06/learning-hidden-matching.pdf) permits asking whether a vertex set contains an edge. Here each cell is charged separately. The depth theorem below uses an ordered representation of known exclusions. No priority claim.

## Board invariant

Keep ordered lists of s active rows and columns. Each active row i has m_i initial columns already excluded, where 0≤m_i<i and the m_i are nondecreasing, indexing from one. Retire both endpoints of every observed hit. The unknown cells are the remaining suffixes. Initially all prefixes are empty. Let

    H = sum_i (i−1−m_i).

This counts available strictly lower triangular cells. At H=0 the only possible permutation is the diagonal, by successively assigning the first remaining row. No additional query is needed.

Choose cuts c between indices c and c+1 such that no available lower cell (i,j) spans two cuts, where spanning means j≤c<i. Query every available lower cell spanning a cut. This extends the excluded prefixes provisionally to M_i, the maximum of m_i and all chosen cuts below index i. Write q=sum(M_i−m_i). Remove hits and compress both orders. Each unhit row now has a prefix obtained by dropping removed columns from its provisional prefix. These lengths are nondecreasing. Since the true residual permutation fits them, the first i rows need at least i available columns in the union of their suffixes, and feasibility of the last s−i+1 rows implies the new prefix at i is less than i.

## Exact potential accounting

Write k_c for the hits across cut c and k for their total. We have

    H_new = H−q−sum_c binom(k_c,2).

Before deleting endpoints the remaining suffixes contain binom(s+1,2)+H−q cells. For a hit across c its row has M_i=c, and its column j is excluded precisely from every row after c. Indeed every row through c has M_l<j, since m_l≤m_i<j and a previous cut ≥j would span the same cell. Hence the two endpoints remove s cells together, with the hit itself already outside the suffixes.

Two hits at the same cut cause no overlap. Between hits at cuts c<d, the earlier hit's column is excluded from the later row. The later hit's column exceeds c, since otherwise that hit would span two cuts. Thus precisely one cross cell is counted twice. The union removes sk−binom(k,2)+sum_c binom(k_c,2) cells. Subtract binom(s−k+1,2) after deletion to obtain the identity. In particular q≤H−H_new, even when the remaining width suddenly grows.

## A constant fraction in one batch

Partition indices greedily from left to right. Starting at a take the longest interval through b with m_b<a. Every strict lower entry within that block is available. Beyond b no row sees column a or any smaller column. Consequently available lower entries link only the same or adjacent blocks. Use the best of three cut sets.

1. All block boundaries, covering every interblock entry.
2. The middle cut inside each odd-numbered nonsingleton block.
3. The middle cut inside each even-numbered nonsingleton block.

Each set is admissible. In a block of size u the middle cut covers floor(u²/4)≥binom(u,2)/2 internal entries. If I and J count internal and external entries, the best covers at least max(I/4,J)≥H/5. Thus H drops by a factor at most 4/5 each time. After more than log base 5/4 of the initial positive H waves the integer potential vanishes. Total queries telescope to at most binom(n,2), with equality on the identity. F205 gives the matching order lower bound for depth.

## A shorter deadline

For R≥2 take R−2 such batches. Now H≤(4/5)^(R−2) binom(n,2). If H>0 take b=ceil((H²/n)^(1/3)). Query every available lower cell plus the diagonal and all available cells strictly above it at distance less than b. This costs at most H+nb. Earlier charges plus H fit the serial budget. Positive displacement of any feasible permutation sums to the magnitude of negative displacement, at most H by the row prefixes. Every surviving row contributes at least b to positive displacement. Query the remaining square in the last batch at cost at most (H/b)². Therefore the excess is at most

    n + 2 n^(2/3) H^(2/3) ≤ n + 2 n² (4/5)^(2(R−2)/3).

Together with F205 this gives exponential order in R for the limiting fractional premium. Constants are loose and the F203–204 constructions can be preferable at small R.

## Validation and failure

Sol stair_cost refuted my original maximum-gap contraction by disjoint swaps across a uniform band. The gap can shrink by just one. The revised prediction and proof use aggregate area. Run python3.13 -B check.py. Reproduce the reviewer's obstruction at gaps 4 through 180. Enumerate all monotone feasible boards through size eight. At each choose the best of the three sets, enumerate injective hit subsets and discard impossible residuals. Check feasibility by the prefix criterion and the exact identity on every feasible reply. At size eight this covers 1430 boards and 20280 feasible responses on nonterminal boards. Check displacement bounds on all permutations through size nine. Total 436320 guarded examples, boards, reply leaves and permutations. Inference unknown.

Saved cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 1c8a1d6f6185d9193b57a50a7e0e08da4a409f55c9efe5c345a5d63cbb619241.

Next optimize the cut family, and implement the work-optimal schedule over deterministic Vepo file predicates. How much headroom remains at realistic panel sizes?
