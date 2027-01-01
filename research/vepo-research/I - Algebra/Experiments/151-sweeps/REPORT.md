# The determinant of opposite lattice flags

This resolves the rational rank question in FLAGS.md for every
overlap depth. It also gives exact inversion without constructing
a dense matrix of completion experiments.

Let L be a finite lattice with top U and Möbius function μ.
Use all weak descending flags A of length h≥1, with A₀=U.
Order rows and columns identically. For integer functions f_i on L,
form the matrix

    M(P,Q) = product over i of f_i(P_i join Q_{h+1−i}).

Write c_i(x) = sum over y≥x of μ(x,y) f_i(y).
Then the **signed determinant** is

    product over flags A of
      ( product over i of c_i(A₁) )
      ( product over j=2..h of μ(A_j,A_{j−1})^(h+1−j) ).

In particular for each f_i the indicator of top this simplifies to

    product over A and j=1..h of μ(A_j,A_{j−1})^(h+1−j).

For partitions of k authors this determinant is nonzero over the
rationals. In positive characteristic p it vanishes exactly for
p<k. Indeed interval Möbius coefficients are products of signed
factorials of integers at most k−1, and the discrete-to-top factor
already contains (k−1)!. See FLAGS.md for the signed cycle proof.
For a general lattice at depth one only the top intervals matter.
From depth two every interval occurs, by freely choosing A₁,A₂.

## Factorization

Let Z(P,A) indicate coordinatewise P≤A. Expand the entries of M by
choosing elements X₁,…,X_h with weights c_i(X_i). Term i requires
both P_i and Q_{h+1−i} below X_i. By monotonicity of flags, all
requirements on P amount to P being below the flag of prefix meets
of X. Similarly Q must be below its flag of suffix meets, starting
at X_h. Hence M=Z K Z transpose. The middle matrix sums weights of
tuples with given prefix and suffix flags.

Here is a local way to compute K on row vectors. Each step changes
only one coordinate or scales each entry. Run sweeps r=1 through h.

1. Multiply by c_r of the first coordinate.
2. Visit j=1 through h−r **in increasing order**. Replace coordinate
   x by y whenever x meet y equals the next coordinate. Sum all such
   transitions preserving the descending flag.

To prove this, write C(r,j) for coordinate j before sweep r on its
active prefix of length h−r+1. A transition requires

    C(r,j+1) = C(r,j) meet C(r+1,j).

The first column X_r=C(r,1) therefore determines every C(r,j)
uniquely as the meet of X_r through X_{r+j−1}. Conversely any tuple
of first-column choices satisfies these equations and remains a
flag during every update. The preceding updated coordinate is a meet
over a shorter interval, the following old coordinate over a longer
one. The initial flag is the prefix meets. Positions frozen at the
ends of successive sweeps give exactly the suffix meets. Thus there
is one transition path per tuple, with the required weight.

Fix the other coordinates for one update. The changing coordinate
lies in an interval [b,t] between its neighbors. Its transition
matrix has entries [x meet y=b]. This equals lower incidence times
the diagonal μ(b,z) times transposed lower incidence, by summing
over z≤x meet y. Incidence determinants are one. Over all blocks
the contribution is one factor μ(A_{j+1},A_j) per flag. Coordinate
j updates h−j times. Multiplying all contributions proves the formula.

This combines [classical meet matrix factorization](https://arxiv.org/pdf/math/0406155)
and the [one-position partition connectivity question](https://arxiv.org/pdf/1603.06428).
The extra step is realizing opposite nested requirements through
the triangle of contiguous meets. No priority claim is made.

## What exact counts reveal

For h overlapping obligations in the staggered construction of
FLAGS.md, all past flags are possible and every future flag can
be tested. If a vector holds populations of partial schedules by
flag, multiplying by M gives the number accepted by each completion.
Rational inversion recovers every population. Therefore any exact
linear interface for those counts needs the full number of flag
coordinates, even though minimization admits the reductions of
PARITY.md and WINNERS.md. For arbitrary unbounded nonnegative integer
populations even adaptive scalar completion queries require that
many calls in the worst case. Fewer queried rows have a nonzero
integer kernel. There are finitely many row subsets, so choose a
uniform positive population larger than the largest absolute entry
in one such witness per deficient subset. The observed transcript
then permits a distinct nonnegative population. This lower bound
does not presume that all populations are realizable by one fixed
offer scheme.

sweeps.Sweep takes lattice elements in a linear extension, the order
predicate, h and optional score rows. It factors Z itself by increasing
one coordinate at a time, coarsest first. There is a unique such
path for each comparable flag pair. Reverse the steps and solve
triangular systems for inversion. For F flags and m lattice elements,
each sweep position uses at most F m incidence entries. Applying all
steps takes O(h² F m) arithmetic operations after setup. Integer
sizes and rational arithmetic matter. The method is polynomial in
h for fixed lattice size and may be costly for many authors.

## Evidence

Run python3.13 -B -m unittest test_sweeps here. Direct construction
matched 40,170 entries in 30 problems. Fraction-free elimination
verified all signed determinants including singular controls.
All 14 invertible cases passed exact inverse tests. Partition examples
included five authors at depth one, four at depth three and two at
depth eight. The four-author three-position determinant was
59143506404248270956230184750022656.

On the 249 frames of Git d6036f206787580a4b0f6d8548b43e1579589ecf,
offer all six pairs independently at each step. Just before the first
overlapping deadline at zero-based position 152 there are two open
obligations ending at 152 and 154. All 60 flags occur among prefixes
that passed earlier deadlines. For each future flag add its two
diagnostic forests at the deadlines, followed by connected checks
at every later revision. These diagnostic additions are allowed
even at the current boundary. Evaluate the comparison schedules
by the independent connectivity checker on a representative per
flag, weighted by exact multiplicity. The 60 answers had only 14
distinct numerical values yet recovered the entire histogram with
an 841-bit total. The sweep used 564 off-diagonal incidence additions
plus scaling against 3,600 dense positions. The counts concern
structural evidence choices, not independent software executions.

Sat Dec 19 20:21:43 UTC 2026 parent 100af3655c386483d7e86e16f70c8bb6a3e8b5db7f6ff4f325433d4d9a08880c new a8f5d93dc0b020d91cd29bbd408c14c4be5132e5c3b74223a2deb7541ecbe790 op 3361. Clean CLI MCP 2bb27f6. Sync lifted 0. Verified 376 retained 3 added bytes modes. Scoped vepo check passed fmt only with host lockfile advisory. 395 tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Saved replays matched. Sol sweeps_review confirmed meet recurrence and determinant. Costs unknown. Next fault-tolerant verification congruences.

Evidence manifest SHA-256 7194ede54dbf18569e349d648294a4b5f774d4c0ef17b37486ffeb51cecd1aca.
