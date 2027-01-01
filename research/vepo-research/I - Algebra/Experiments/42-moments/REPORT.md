# A stronger observer with an easier equivalence test

A route makes each of m outputs a literal from a fixed q-letter alphabet or a copy of one of n input positions. A finite rational distribution chooses the entire route, allowing arbitrary dependence among its components. Observe the exact joint probability laws on any ≤k output positions at every concrete input. Independently randomized stages may be composed. Fix K=min(k,m), d=q−1 and q≥2.

At fixed q and k this equivalence is polynomial for explicitly weighted alternatives. Yet ignoring probabilities and asking only which outputs can occur gives a coNP-complete problem at binary width four or alphabet size q≥3 and width ≥q (39-routing). Exact weights let us compare coefficients algebraically. This easiness claim concerns the stronger *equivalence test*. It does not decide the weaker test by itself.

## A calculus of partial colorings

Reserve one letter. On each input use the basis 1 and the d indicators of nonreserved letters. Products over distinct coordinates form a basis for all functions on words by tensoring the single-coordinate basis. Keep only degree ≤k. Use the analogous basis on the output. A route pulls back a product by substitution. A contradictory pair on the same variable or a failed literal makes zero. Successful literal tests disappear. Repeated equal indicators collapse. The result is zero or a single basis element of no higher degree.

Average these pullback matrices with the route probabilities. Rows indexed by output tests and columns by input tests give a canonical representation. All specified probabilities are entries evaluated at inputs, with reserved letters expanded as one minus the sum of other indicators. Conversely the tested probabilities determine every coefficient by basis independence. An explicit separating input sets the nonreserved letters of a nonzero difference coefficient of smallest input support, leaving all others reserved. Only that monomial in the chosen test row contributes.

Independent composition multiplies matrices with the later transformation on the left. The empty test gives the common unit of mass. Contradictory requirements explain why simply multiplying separate one-position probabilities fails. For example equal mixtures of 00 and 11 versus 01 and 10 agree at width one but disagree at two. The method is exact for arbitrary independent prefixes and suffixes in this language. It excludes reusing one hidden choice across two stages unless represented jointly.

## Exact dimension

Define M(s,t,d) as follows. Columns are words of length s over d literal labels and t variable names, using every variable. Rows are pairs (a,b) of words over those d labels of lengths s,t. Entry one means that substituting b into that column yields a. Otherwise zero. Denote its rational rank by r(s,t,d). The exact affine dimension of observable laws is D given by

    D+1 = Σ_{s=0}^K binom(m,s) Σ_{t=0}^{min(n,s)} binom(n,t) r(s,t,d).

To see the split, in the vector space on single-site choices take the reserved literal and each other choice minus this reserved literal as a basis. Tensor across output sites. A basis column supported on sites S contributes solely to tests on precisely S. Missing one site marginalizes a difference to zero. Adding an extra site tests the reserved symbol against a nonreserved indicator. Within S, a word using exactly a variable set U contributes only to input monomials with support exactly U, since each selector requires a nonreserved color. The corresponding block is M. The empty support contributes one normalization dimension. In particular the formula uses only matrices depending on q,k beyond elementary binomial coefficients.

For q=2 every block has rank one. If d≥s the entire s-level has rank (n+d)^s per output subset. Assign to each used selector a distinct nonreserved marker absent among the column's fixed letters. Enough exist since distinct selectors plus positions containing literals total at most s. The corresponding observation can also match columns replacing some selector occurrences by their marker literals. Induct on the number of selector occurrences to recover each column independently. Thus when q>K the laws exactly recover the k-coordinate marginals of the original selector choices, including reserved literal cases by inclusion-exclusion.

Sol moment_review independently derived the rank blocks and the following sharp converse. With one input, the single-site difference space has dimension q with basis selector minus literal a, one for each a. On substituting letter a the kernel is just its corresponding line and the other q−1 images are independent. On s sites, the common kernel is therefore spanned by basis words containing every letter, since each substitution kills the words containing its label. The rank counts words omitting at least one label. For n≥1 embedding this restriction proves strict rank deficiency when K≥q. For n=0 all columns remain independent per level.

## Compression and limits

Every weighted family admits a representative on at most D+1 of its own deterministic routes. This is discrete [Carathéodory–Tchakaloff compression](https://www.math.unipd.it/~marcov/pdf/CATCH-DRWA17.pdf) applied to the exact function space above. The bound is sharp even allowing arbitrary replacement routes. Convex hulls of any D deterministic columns lie in a finite union of proper affine subspaces. Rational mixtures are dense in the full finite hull, which has relative interior, so some rational law avoids them all.

The implementation streams positive rational weights. Retain an independent basis of original columns and echelon pivots expressed in that basis. When a new column is dependent, get a null relation with coefficient one on it. Subtract the largest nonnegative step from the weights along the relation preserving nonnegativity. The mass coordinate ensures conservation. Remove one vanishing column, substituting its relation in the pivot expressions if necessary. Some basis columns may have zero weight during streaming. At the end drop those. At most D+1 chosen columns persist between updates. Rational output weight size is polynomial in input bit size and rank, since an independent subsystem has a nonsingular 0/1 minor and its right side uses at most the product of the original denominators. This does not bound computation by the cost of just emitting the final mixture.

## Checks

Independent direct evaluation and rational elimination agreed with both the pullback and formula for all 19 settings in verify.py, through four outputs and four letters. Seed 421. Eighty random pairs gave 80 replayed witnesses. Composed matrices matched explicit pair products. Across 160 laws support fell from 2,640 to 1,935, with direct probability checks on all inputs and selected coordinate sets. Total 173,639 evaluation terms. Uniform on all 256 binary routes from two inputs to four outputs reduced to 13 at width one and 37 at width two. Uniform on all 216 routes from two inputs to three outputs with four letters could not shrink at width three. No native speed claim.

Python 3.13.12, assertions and pipe failure propagation. In this evidence folder run

    python3.13 -B verify.py | diff - result.txt

No Slot edits. Delta c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315 on Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. No timing. Inference costs unknown. Next investigate when an observation of failure or provider guards destroys bounded-degree closure.

Evidence manifest SHA-256 512a55cedc0c0f36cce409226827bb4058222d469387137a169cba691936509c.
