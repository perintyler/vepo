# Comparison bases on binary lengths

Use flat_suite on two sequences with literal (length,) or Boolean
(name, zero_length, one_length) stages. A mask enables named decisions
consistently across both plans. Observe exact equality of the two
concatenated outputs, one answer bit per mask. Token positions in each
stored arm are arbitrary and fixed. Compare **all** returned settings.
A failure is conclusive. With exact construction, passing proves equality
at every setting. No assumptions about alphabet size, layout agreement,
or read multiplicity. No hidden effects or changes in stored words.

## Why the basis is enough

First compare the two affine length functions. A differing intercept
or slope supplies one guaranteed rejection. Otherwise encode a word
for each symbol by its position polynomial with a 1 at each occurrence,
least significant position first. Each output is obtained by multiplying
each selected arm polynomial by the current prefix power of t and adding.
For prefix function P and bit x_i let U=P x_i. The two coefficient
functions are P−U and U. Subsequent prefix power is

    t^a P + (t^b − t^a) U

for arm lengths a and b. A literal only scales P. Thus 1 and one U
per named stage across both plans span all coefficient functions.
On the support of U the prefix length equals a constant plus the sum
of earlier accumulated slopes d_j times x_j for names j other than i.
Remove the minimum prefix monomial from each column. The resulting
column is x_i times the product over j of

    t^(max(0,−d_j) (1−x_j) + max(0,d_j) x_j).

Deduplicate columns. Divide every d by the common gcd g (default 1)
using z=t^g. Each column degree in z is bounded by its width, the
sum of absolute divided slopes. No storage proportional to literal
lengths is needed.

**Exact mode.** Take t the positive g-th root of 2. At z=2 the reduced
rows are integers. Spanning them over Q suffices for every real linear
combination of the columns, including every symbol difference using
the removed scales. Vanishing at t implies equality of words. Group
digits by exponent modulo g. The powers 1 through t^(g−1) starting
with t^0 are independent over Q by Eisenstein at 2 for X^g−2. Within
each residue class binary expansion is unique. This use of algebraic
numbers is only in the proof. Reject widths above max_shift before
forming large powers. Adjacent huge but coprime changes may exceed it.

**Randomized mode.** Use the prime p=2^521−1 and work over F_p(t).
Every indicator difference is detected coefficientwise even there.
A nonzero maximal minor over F_p(z) remains nonzero when z is replaced
by t^g formally. Its degree in z is at most the sum S of column widths.
For a fresh uniform point of F_p after lengths are fixed, the probability
of rank loss is at most S/p by the univariate root bound. Reject S≥p.
A row basis at preserved rank must also be independent and spanning
formally. This event covers all fillings simultaneously, even ones
selected after the masks. We never infer token equality from a word
evaluated in the finite field. A numeric basis attaining the column
count proves completeness deterministically even at a fixed point.
Otherwise the risk is over construction, not conditional on the
returned suite or its size. Never select a favorable draw. Use a union
bound over runs, or require zero returned risk for exact deployments.
At z=1 swapping two optional letters can fool the sampled basis.

## Construction and limits

Start with one all-ones partial row. For each distinct name extend
the retained rows with each of its two diagonal multipliers, including
the activation zero for disabled own-name columns. Each image of a
spanning set spans the corresponding image. Eliminate and keep original
independent candidates and their labels. Induction proves completeness.
For k bits and c distinct columns including 1, at most c masks are
returned after O(k c³) arithmetic for elimination plus preprocessing,
mask copying and O(k c) powers (binary modular exponentiation in random
mode). The implementation stores O(c² + k c) entries after scanning
the stages. With maximum width W, exact reduced rows have polynomial
bit cost in c and W. At each elimination the primitive residual is
proportional to bordered minors using the pivot rows already subtracted
and their pivot columns. This follows by solving to zero those columns,
with triangular independent pivots, then clearing the determinant.
An unmodified row has at most W+1 bits per entry. Thus O(c(W+log(c+1)))
bits suffice by determinant expansion, also for products before gcd.
No polynomial in log W guarantee here. These are probe bounds, not
bounds on provider work to emit words. Extra tests can survive, even
for identical plans with only optional letters where all-on suffices.
