# The ambiguity exponent for deleting an optional event

Fix c≥1. Input is a nonzero finite series S on a binary alphabet, represented by an acyclic, epsilon-free, unweighted NFA of total graph size N. Each word labels at most c accepting paths. Count every accepting path. Decide whether S=P (1+z) for a finite multiset P with nonnegative integer coefficients, where 1 denotes the empty word and z is a specified single token. The same bounds hold when only the terminal length histogram 1+t is specified.

**Theorem.** Under SETH there is no deterministic O(N^(c+1−ε)) algorithm for any ε>0. There is a randomized O(N^(c+1) polylog N) bit algorithm with bounded one-sided error. The corresponding randomized lower bound requires randomized SETH. Even unambiguous inputs face a conditional quadratic lower bound. This concerns recognition from scratch. No requirement to output the factor graph.

## Why c+1 checkers fit in c paths

Set k=c+1. Split the variables of a fixed-width CNF into k groups of at most ceil(n/k) variables. Encode each partial assignment by its mask of clauses it fails to satisfy, appending one forced zero. A binary tableau presents k masks interleaved by clause. A deterministic layered checker per group recognizes its valid masks by a trie with skipping transitions for other columns. Distinct assignments giving the same mask share the same path. Complete with a layered failure sink through the common tableau length m. The second checker also uses a running AND bit to reject any all-one row. All checkers accept simultaneously iff the formula is satisfiable, as each valid mask can choose its own partial assignment.

This part parallels the automata intersection reduction in [Lemma 6.4](https://arxiv.org/pdf/2501.14725). The extra step is to encode k-way intersection using only k−1 accepting paths per word under exact factorization.

Let A count acceptance of the first checker and T count rejections among the other c checkers. Use z=0 and set

    S = A + T z + T zz + A zzz.

All layers have distinct lengths. Implement by disjoint deterministic branches with fixed appended tails. Multiple initial states can be removed by consuming the first bit into disjoint branches. The graph uses O(2^(n/k) poly(n)) states and edges since the number of distinct clauses is polynomial for fixed width. Peak ambiguity is exactly c by setting the dummy row to all ones. A is nonzero, so longest words force z even under the histogram query. The unique signed quotient is

    P = A + (T−A) z + A zz.

Injectivity follows from the lowest differing coefficient. P is nonnegative iff no tableau is accepted by every checker, exactly UNSAT. An exponent saving ε would decide every fixed-width SAT in 2^((1−ε/k)n) poly(n), contradicting SETH. First Sol review confirmed the weaker c-checker construction and derived the sign argument below. Second Sol review checked the strengthened lower bound, sparsity and randomization distinction.

## A first error cannot cancel

The unique formal quotient has integer counts R(w)=S(w) unless w=vz, when R(w)=S(w)−R(v). If no negative occurs then R is finite, since beyond the support of S these equations add two nonnegative values to zero. At the first bad length every coefficient lies between −c and c, and all outliers from {0,...,c} are negative. Thus

    F(t) = ∑_w t^|w| ∏_{j=0}^c (R(w)−j)

is nonzero exactly when division fails. All nonzero summands at the earliest bad length have the same sign. This avoids squaring the range polynomial.

Recognize R by original paths followed by an optional signed z tail. Copy each transition into an original final state with a parallel edge to a new final state, include initial empty acceptance there, and add its weight −1 z-loop. Only this new state is final. For every degree r with nonzero coefficient in the falling factorial take the synchronous product of r copies, so the coefficient of w is R(w)^r. The only cycle is the all-tail loop of weight (−1)^r. Stop at first arrival there to get a polynomial H_r(t). Thus (1−t²)F is a linear combination of H_r(t)(1+(−1)^r t). It has degree O(N), with O(N) bits per coefficient for fixed c since R(w) has magnitude at most c times one plus word length and the alphabet is binary.

Evaluate each H_r at a single point by a DAG sweep in order of summed topological indices, multiplying by that point on each edge. Tuple states and same-letter tuple edges each number O(N^r) in total. No length loop is needed. A nonzero numerator coefficient has O(N) distinct prime divisors at most. Choose a random prime in [N³,2N³] with an increased constant for small inputs, then a uniform residue. The prime number theorem and polynomial root bound give bounded error tending to zero. Even trial division for primality uses expected O(N^1.5 polylog N) bit work by rejection sampling. One may cap attempts and return inconclusive. A nonzero evaluation certifies failure. Zero evaluations alone never certify successful factorization. Try both letters for the histogram question or use a longest word to force the last token. The prototype checks exact polynomial coefficients and separately compares fixed point evaluations, without implementing a probabilistic acceptance policy.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, Delta ada739d87c6fa2bce37984c5c2eeb04b8b127be939d9a8cf5550a46dc54c045d. With PYTHONPATH pointing to Slot research/delta-algebra and 62-series run python3.13 -B on tableau.py and general.py here, comparing result.txt and general.txt. Seed 630. For c=1 and 2 the reduction on 132 formulas reproduced direct satisfiability with exactly the promised peak ambiguity. Of these 118 were satisfiable, hence impossible products. The explicit solver agreed in every case, 62's exact compact algorithm on eight controls. The exact numerator had its first nonzero coefficient precisely at the middle obstruction when present. 92,327 synchronized edge visits. On all nonzero binary series through length two with counts ≤2, 4,372 specified-letter checks, 34 feasible. All agreed with direct recurrence, pairwise disjunction agreed with 61, and one integer and one modular topological evaluation matched the exact polynomial at their points. 954,360 synchronized edge visits. No timing or probabilistic empirical claim. Next generalize the upper to arbitrary fixed terminal stages.

Evidence manifest SHA-256 42c8a1d6cc7354e63380e91f6f9c0c6af7ded701d69c06d55b095a002f2577c0.
