# Scheduling arbitrary pair offers for a fixed number of evaluators

Use CONSORTIUM.md. At each revision any subset of author pairs may
be offered, with arbitrary fixed nonnegative integer prices. Retain
only inclusion-minimal lifetime intervals as in CHECKPOINTS.md.
Their distinct starts and distinct ends have the same order. Thus
the open intervals form a queue. Let h be the largest simultaneous
queue length, counting both endpoints.

## State count and exact algorithm

Track the partition of connected authors in each active interval.
In queue order P₁ ≥ … ≥ P_h, where larger means coarser, since all
selected comparisons in a younger interval are also in older ones.
Such a weak chain is called a flag. Append the discrete partition
when an interval starts. Process each comparison offer separately,
choosing whether to pay its price and join its edge into **every**
active partition. Keep the cheapest predecessor per resulting flag.
At a deadline require the oldest partition to be connected, then
delete it. The first coordinate is fixed on survivors so deletion
creates no ambiguity. Induction proves optimality because each
continuation acts identically on equal flags. Use flags.solve(k,
frames, offers), returning None on infeasibility.

Let F(k,h) count flags for k authors. F(k,0)=1. Choosing the finest
partition into j blocks leaves F(j,h−1) coarsenings. Thus

    F(k,h) = sum over j of S(k,j) F(j,h−1)

with S the Stirling numbers of the second kind. For fixed k this is
a polynomial of degree k−1 in h. Equivalently enumerate strict chains
of lengths r≤k with positive repetition counts summing to h. Maximal
chains exist, giving the degree. There are at most F(k,h) records at
each layer. The solver is polynomial for fixed k with additional
work linear in the explicit flag length per transition at fixed k.
Trace pointers cost additional storage. This does not yield a
polynomial bound when k varies.

These deterministic states are all necessary in the worst case.
Use the staggered h windows of CONSORTIUM.md with a final common
tail check. After all windows have opened and before the first
deadline, every flag is reachable by joining the desired partition
at each opening. Later finer joins preserve earlier positions.
To separate two flags, choose a differing position and the cut
completion of EVIDENCE.md connecting that position for one flag
but not the other. Apply it at the first deadline. Older intervals
of the successful side are automatically connected. Wait through
the chosen deadline and then connect everyone. This tests only
future incidence and needs no freedom to modify the fixed frames.

## Linear lower bounds

For these windows all weakly increasing future flags Q are realizable
by comparisons at the successive deadlines. The compatibility matrix
M has entry one iff every P_i joined with Q_i is connected. Any
factorization into a linear prefix summary and linear functional per
suffix needs dimension at least its rank over the chosen field.

Over **every field** the rank is at least (h+1)^(k−1). Use only
subgraphs of a fixed star. Each of its k−1 edges occurs in the first
a positions on the prefix side and after the first b on the suffix
side, with a,b in 0 through h. Success requires a≥b independently
on each edge. This submatrix is triangular with unit diagonal in
a linear extension of the product order. Thus the degree in h is
sharp even with linear summaries. It is not a running-time lower
bound for offline optimization.

At h=1 this is the [connectivity matrix studied by Burgos](https://arxiv.org/pdf/1603.06428).
For h=2 the full matrix is nonsingular over the rationals. To see
this expand each connectivity indicator as a sum over common upper
bounds x of the Möbius coefficient μ(x,U), U connected. For the
two factors with upper bounds x,y, the row condition becomes

    (P₁,P₂) ≤ (x,x meet y)

and the column condition becomes (Q₁,Q₂) ≤ (x meet y,y). Strip
off the invertible flag incidence matrices. The remaining blocks
are indexed by m=x meet y. Each block on x,y≥m has entries

    μ(x,U) μ(y,U) [x meet y = m].

The two outer factors are nonzero diagonal scalings. The middle
matrix factors as the incidence matrix of [m,U] times the diagonal
of μ(m,z) times its transpose, by summing over z≤x meet y.
Every partition-lattice interval is a product of partition lattices
on groups of merged blocks. On r blocks the bottom-to-top coefficient
is (−1)^(r−1)(r−1)!, since summing the products over partitions
counts permutations by cycles with their signs and cancels for r>1.
This proves all needed nonvanishing. General rational nonsingularity
for longer flags remains open in this experiment.

## Finite results

Run python3.13 -B -m unittest test_flags here. Across 420 small price
and availability problems, 65,661 subsets agreed with the optimizer,
including 287 infeasible instances. Sixteen staggered tests attained
the state count. At k=4,h=3 the 154 by 154 matrix had ranks 72,148,
154,154 modulo 2,3,5,101 respectively. All ten tested dimensions
were full rank modulo 101. This finite evidence does not prove the
general conjecture.

On the 249 Git frames at d6036f206787580a4b0f6d8548b43e1579589ecf
the maximum overlap after removing redundant obligations was only
two. All three product-price controls matched CONSORTIUM.md. The
other prices and availabilities below are seeded simulations on
the real frames, with every solution checked by the independent
spanning-forest criterion.

| Authors | Available pairs | Peak flags | Paid-edge transitions tried | Selected | Price |
| ---: | --- | ---: | ---: | ---: | ---: |
| 3 | All | 12 | 1852 | 345 | 4989 |
| 4 | All | 60 | 10088 | 519 | 5857 |
| 5 | All | 358 | 55455 | 690 | 6719 |
| 3 | Sparse | 9 | 1111 | 344 | 6501 |
| 4 | Sparse | 37 | 3680 | 518 | 8891 |
| 5 | Sparse | 217 | 12709 | 690 | 11780 |

The binary rank gap suggests retaining cheap representatives of
linear spans to reduce optimized states even when no pair of
deterministic states is interchangeable.

Sat Dec 19 20:11:23 UTC 2026 parent f034d8f3c8746da832233c855a58a1836592db4a6ca55e59931da727f611469e new efbdffd7248ed870b8c729f2e3d0ebc55259a623552f492bd0fb102f1fad9b71 op 3356. Clean CLI MCP 2bb27f6. Verified 367 retained and 3 additions bytes modes. Sync lifted zero. Scoped vepo check passed fmt only host lockfile warning, 387 Python tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py panel.py rank.py here. Saved outputs matched. Sol flags_review derived two-position proof. General characteristic-zero conjecture unresolved. Cost unknown. Next representative pricing and parity ranks.

Evidence manifest SHA-256 4b8ea9555a8d2f583c1a9260859f64c92a78c6c796a03667ca6cf5da00384fbb.
