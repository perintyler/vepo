# Exact price preservation with fewer states than recognition

For the temporal comparison problem of FLAGS.md, two overlapping
obligations already admit strict compression when optimizing one
solution. For k authors the binary rank of that flag compatibility
matrix is exactly

    1 + 2 ( S(k,2) + S(k,3) + S(k,4) ),

where S counts set partitions into the indicated number of blocks.
The encoder below uses precisely that many coordinates. It never
constructs the full compatibility matrix.

## Proof and coordinates

Adopt the [rank-based representative method of Bodlaender, Cygan,
Kratsch and Nederlof](https://arxiv.org/pdf/1211.1505). A link between
two partitions has indicator one for a connected join. Over the binary
field this equals the parity of the number of their common coarsenings
into one or two blocks. Indeed a join with r classes admits 2^(r−1)
such coarsenings, by fixing one class on the first side. This is also
the usual single-position factorization into 2^(k−1) coordinates.

Expand the product of both link indicators using coarsenings x and y.
In FLAGS.md order the past partitions P₁≥P₂ and future partitions
Q₁≤Q₂. Put m=x meet y, the partition into nonempty intersections.
The term is the product of

    [P₁≤x][P₂≤m]  and  [Q₂≤y][Q₁≤m].

Viewed as columns over all weak flags, these are incidence columns
at (x,m) and (y,m) with the second flag reversed. Full incidence
matrices are unit triangular in linear extensions. Thus the rank is
the sum of ranks of the middle coefficient blocks, one for each m.
The entries are [x meet y=m], with at most two classes each in x,y.
Unused columns contribute zero.

* One class in m contributes one constant.
* Two classes give the matrix [[0,1],[1,1]] on the ordered choices
  U,m. Use the two row indicators directly and multiply the column
  indicators by this matrix.
* Three classes admit three binary splits isolating one class.
  Four classes require the three balanced splits of the four classes,
  since every side intersection must occur. In either case the block
  is the three-by-three matrix with ones exactly off the diagonal.
  Its rank is two. For the three row indicators a,b,c use (a+c,b+c).
  For column indicators d,e,f use (e+f,d+f). Their dot product gives
  exactly the off-diagonal terms in characteristic two.
* More classes are impossible.

This proves both the formula and a minimum-width binary inner product
representation. parity.vector takes coarsest-first flags on both
sides. Reverse the temporal order on the future side before calling
it with right=True. Bits are packed in one Python integer.

## Keeping representatives

Sort the current flags by increasing cost. Retain only those rows that
increase binary rank. Each discarded row is the sum of retained rows
at no greater individual price. Any suffix accepting that row has
odd dot product with at least one of them. Future choices can be
replayed verbatim at that cheaper prefix. Obligations not yet started
are independent of the replaced history. This argument works even
between offers within a revision, and iterates through all reductions.
Only one optimum is promised. Multiplicities, counts of optimal teams
and behavior under restrictions on past choices need separate handling.

Use parity.solve with the same inputs as flags.solve. It leaves layers
wider than two unreduced. That preserves correctness even when the
maximum overlap is larger. Run python3.13 -B -m unittest test_parity
here. Feature enumeration is exponential in authors and the reference
implementation repeats sorts and elimination. This is intended for
small author counts.

## Checks

At k=2 through 5, both widths, 134,875 past and future pairs checked
the exact dot product. For each fixed future the cheapest accepted
past stayed equally cheap with a randomly priced basis. Another 370
small histories agreed with the full optimizer including infeasible
cases. On Git d6036f206787580a4b0f6d8548b43e1579589ecf all nine
seeded scenarios of FLAGS.md retained their optimum price and passed
independent connectivity verification. Selected results below use
arbitrary simulated prices and all pairs.

| Authors | Peak flags before / after | Offers applied before / after | Added packed row XORs |
| --- | ---: | ---: | ---: |
| 3 | 12 / 9 | 1852 / 1753 | 679 |
| 4 | 60 / 29 | 10088 / 7402 | 7071 |
| 5 | 358 / 101 | 55455 / 26399 | 47439 |

The counts exclude encoding and sorting. Fewer states can help space
even when extra arithmetic costs more than the saved transitions.
Optimal binary dimension also need not be the smallest number of
representatives achievable by a nonlinear method.

Sat Dec 19 20:14:05 UTC 2026 parent efbdffd7248ed870b8c729f2e3d0ebc55259a623552f492bd0fb102f1fad9b71 new 6c32cc433359ce67c8eb5ec0f9e6ecf8a2a36a4e915d16bcb16fdb2ecb54cd38 op 3358. Clean CLI MCP 2bb27f6. Sync lifted zero. Verified 370 retained and 3 additions bytes modes. Scoped vepo check passed fmt only with Cargo.lock advisory and 390 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Saved outputs matched. Sol parity_review confirmed proof and prefix/suffix meet generalization. Cost unknown. Next nonlinear minimum representatives and sharp lower bounds.

Evidence manifest SHA-256 712e3a4b4b4274b06d5d2f05514ce3ba04942f54d932088a022026175837e1fd.
