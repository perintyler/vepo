# Right division by an arbitrary fixed edit menu

For fixed c≥1, fixed alphabet and fixed nonzero multiset Q, take nonzero finite S represented by an acyclic unweighted NFA of size N with at most c paths per output. Ask whether S=P Q for an unknown finite nonnegative integral word series. There is a randomized O(N^(c+1) polylog N) bit algorithm with bounded one-sided error. This includes any fixed terminal histogram since there are constantly many Q to try. Constant factors can grow rapidly with Q and c. The result measures verification of a proposed kind of independent stage.

## Signed quotient

Choose a shortest supported token sequence t of Q and let d be its count. Write E_t X(w)=X(wt). A contributing Q word in a product ending t has length at least |t|, so it ends in t. Hence E_t S=P E_t Q. Put E_t Q=d+H, with H having zero constant coefficient. Only one candidate exists as a rational formal series

    R = (E_t S) (d+H)^(-1).

Check S=R Q separately. For example Q={a,b} and S={a} give R=1 when t=a but fail multiplication. Also check that R has nonnegative integral coefficients. Together these imply finite support because any positive term contributes positively to a word in S by appending t.

If all shorter coefficients are valid, then

    d R(w) = S(wt) − (R H)(w)

is an integer at most c. Write m=floor(c/d). For d=1 use f(x)=∏_{j=0}^c(j−x), strictly positive on the only possible first errors, negative integers. For d≥2 take the product of squared roots at 0 through m−1, times (m−x) when d divides c or (m−x)² otherwise. Degree is at most c+1 since in the second case c≥2m+1. This vanishes on allowed integers and is strictly positive on invalid lattice points at the first failure. Therefore sum f(R(w)) by length to test validity. Sum (S(w)−(RQ)(w))² by length for equality.

## Evaluation bound

E_t changes only final weights by the transition product on t. The inverse is a constant-size signed tail recognizing the geometric series with ratio −H/d and overall scale 1/d. Each nonempty H word gives a weighted path back to its initial state. Join after the acyclic part by distributing first tail transitions over final weights and accounting for the empty continuation. Multiplication by fixed Q similarly adds only a constant-size tail. This uses standard [weighted automaton operations](https://www.cs.brandeis.edu/~cs136a/CS136a_docs/Mohri_WeightedAutomataAlgorithms_Handbook.pdf).

For each power k≤c+1, form synchronized products. All cycles lie among constant-size all-tail tuples, since each component otherwise moves strictly forward or enters the tail. At a field point evaluate walks in topological order up to entry, then use the fixed all-tail matrix resolvent. There are O(N^k) states and same-letter edge tuples in total. Before all-tail entry a walk has O(N) steps. Clearing constant-degree tail determinants leaves polynomials of degree O(N), with O(N) bits per coefficient after clearing fixed rational denominators to linear powers. Indeed each path has O(N) steps, with a constant branching tail, and acyclic paths in the original graph are described by subsets of ordered edges. Denominators have constant term one prior to scalar clearing. Avoid primes dividing fixed denominators and discard poles at evaluation. Random primes and field points as in 63 therefore suffice, with union bound over the fixed set of candidates. Nonzero evaluations prove rejection. This is a theorem, not a claim of a production acceptance test.

## Two unit alternatives

If t has coefficient one and is suffix-incomparable with every other Q word, E_t S must equal P. A shorter suffix must be a suffix of t and a longer one must end with t. Nonnegativity and integrality are immediate and only the O(N² polylog N) squared equality test remains, independent of c. This covers suffix codes.

For two distinct words the complementary case is Q=(1+r)u for nonempty r. Experiment 63 applies with its marker replaced by r and the whole result followed by u. The four terms still have distinct lengths and the same counts. Shortest outputs force terminal word u and longest force ru, even if supplied only the terminal histogram with a single count at each of two distinct lengths. Thus deterministic O(N^(c+1−ε)) would contradict SETH in this comparable case. This uses 63's reduction, related to [k-way DFA intersection](https://arxiv.org/pdf/2501.14725). Independent Sol review covered the upper bound and isolation rule. The comparable case extension came separately.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf, Vepo clean 2bb27f6, Delta ada739d87c6fa2bce37984c5c2eeb04b8b127be939d9a8cf5550a46dc54c045d. With PYTHONPATH pointing to Slot research/delta-algebra, 50-anchors and 62-series run python3.13 -B on test.py and panel.py here. Test.py evaluates the rational recurrence through maximum S length plus maximum Q length. After that, if no failure has occurred, remaining coefficients vanish by recurrence. It checks exact multiplication and compares with 61 plus exact Q identity. All 21,860 trials agreed for nonzero binary series through length two and multiplicity two, ten fixed divisors. 214 valid, 8,001 negative, 7,965 fractional and 5,680 multiplication failures. Classification records the last bad value seen at the first failing length. This checks the local sign test. The general randomized method remains theoretical.

On 50's 71 Git pairs, earliest LCS gaps share no token across alternatives, otherwise the LCS extends. Of 187 differing gaps, 103 were isolated in both directions, unchanged by appending their compulsory anchor. The other 84 had an empty alternative. 25 pairs had an isolated first gap, 27 an isolated last gap, 32 at least one, 16 all. No savings claim. Next exploit actual context even for the hard optional edits.

Evidence manifest SHA-256 0a0bd48748b9f83067b8bb86a0992b2ed5e040ac415bc19d2d0293fab40718dd.
