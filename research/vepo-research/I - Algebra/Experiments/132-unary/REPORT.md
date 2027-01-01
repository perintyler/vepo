# Learning independent schedules with individual job preferences

The hidden optimizer returns one schedule maximizing an additive preference
over its nonempty winner set W. It keeps its primary cost private.
A learner may adapt its preferences. Count oracle calls. Domain sizes
and applicable structural promises are public. Run python3.13 -B -m
unittest test_unary in this directory.

## An exponential obstruction

Use 2k data bits x and a gate bit b. Let u=sum(x)−k. The base objective
(u²−1)² has all schedules at levels k−1 and k+1 as minima, with b free.
For any target y of weight k, use the alternative objective

    (u²−1) ((2k+2)u² − Hamming(x,y) − (1−b)).

It is zero at both base levels. At level k it is exactly the distance
to (y,1). At all other levels the factors are strictly positive. Both
objectives have degree at most four. This adds just (y,1), destroying
independence of the gate. The functions energy, detectable and probe
in unary.py implement the construction.

Resolve ties in favor of base schedules. For the new winner to change
a reply it must strictly beat all its single data-bit flips, since they
belong to the base. Each unary score therefore singles out at most one
target, fixed by the signs of its data preferences. Even there the gate
penalty must be smaller than the least loss on flipping a data bit.
For the base transcript to distinguish every alternative requires at
least binomial(2k,k) queries. The randomized coupling of HIDDEN.md gives
the same order for bounded error below one half. Yet **one quadratic
tie preference**, −u², separates all alternatives from the base.
This is a separation on this family.

## Superpolynomial already at degree three

Use two m-bit words a,b, bit s, and one Boolean z_ij per i<j.
Let D be the Hamming distance of a and b. Start with (D−1)². Replace
every quartic term 8 a_i a_j b_i b_j by 8 z_ij b_i b_j and add for each
pair

    9 (a_i a_j − 2a_i z_ij − 2a_j z_ij + 3z_ij).

A wrong auxiliary bit costs at least nine and can improve the substituted
term by at most eight. Thus the base winners have correct products,
D=1 and either s. For target word v add

    (D−1) (1 − (Hamming(a,v)+1−s)/(m+1)).

Multiply the entire new energy by m+1 for integer coefficients.
The new term is zero at D=1, nonnegative at D≥2, and at D=0 leaves
total cost before scaling equal to the distance fraction. Exactly one
winner is added, with a=b=v and s=1. Gate independence fails.

For distinct targets v,w choose a coordinate where they differ. Flip
that bit of b in each added assignment. Both resulting points are base
winners and their vector sum is unchanged, auxiliaries included.
An additive preference cannot strictly prefer both original targets
to the base. The same lower bound argument gives 2^m queries in the
exact deterministic case, with 2m+1+binomial(m,2) variables.
The exponent is of order square root of the input dimension. The
quartic result gives a linear exponent.

## Three positive controls

*For a promised meet- and join-closed family* query the least winner
by minimizing the sum of labels. Then for each threshold x_i≥t give
meeting it higher priority than minimizing that sum. The result detects
an impossible threshold or is the least winner meeting it, by meet
closure. Reuse the answer across skipped labels. A vector belongs
exactly when it dominates the least answers for all its stated labels.
Indeed their join is the vector. The empty product is trivial. The
closure function uses at most one plus the sum of domain sizes minus
the number of jobs. Compare [closure queries for Horn learning](https://arxiv.org/abs/1503.09025).
For full relation learning this order is sharp on binary domains.
Allow arbitrary threshold implications from a first half of the jobs
to the other half. All edge subsets yield distinct relations, by setting
one left job high and one right job low with all other implications
satisfied. An n-bit reply distinguishes at most 2^n outcomes.

*For a promised binary constraint network* query joint support for
each pair of values, rewarding each specified equality by one. Record
all projected tuples of every reply. An unsupported tuple is impossible
to obtain and a supported one must be returned when tested. Membership
is exactly consistency with these tables, including singleton domains
for a one-job problem. The binary function implements this test.
Compare [partial queries for constraint acquisition](https://arxiv.org/abs/2003.06649).
Here the oracle supplies an optimal completion. For Boolean jobs the
quadratic query bound is sharp even to test a given split. Constrain
each half to have at most one selected job. Forbid one additional
cross pair. This removes one winner while preserving both projections.
There are quadratically many possible deletions as in HIDDEN.md.

*For an arbitrary hidden quadratic energy*, a proposed split A,B
can be checked even if W has no binary constraint representation.
Obtain a sample of winners affinely spanning all winners with the
unary queries of TEAMS.md. Test every recombination of an A projection
and a B projection from that sample, by maximizing exact coordinate
agreement. A missing point disproves independence. If all are present,
four-corner differences vanish on the sample grid. The mixed bilinear
form vanishes on the two projected difference spans. Cost separates on
the product of the affine hulls. Recombining any winners then preserves
optimality by minimality. This uses O(n²) calls for Boolean jobs. The
deletion example just given uses quadratic penalties and applies here
too. Finding the full partition efficiently is the next question.

## Controls

The quartic implementation checked 554,704 objective values for 350
targets and 2,857 preferences. The cubic construction checked 532,752
profiles, exact polynomial degrees by finite differences and 155
midpoint pairs. The two learning procedures were checked on every
nonempty relation on domains 2×2×2 and 2×2×3. Of 4,350 relations, 392
were closed under both operations and 1,746 were binary networks.
The pair table test recovered the binary projection hull on every
input. A separate quadratic grid test agreed on 3,538 proposed splits.

On the six variable jobs from OPTIMA.md at Git
d6036f206787580a4b0f6d8548b43e1579589ecf, each primary winner relation
was first checked exhaustively for meet and join closure. These
restricted domains, their order and the closure promise were supplied.
The closure learner took seven calls for eight winners at three phases
and eleven for 216 winners at four. The binary learner took 19 calls
at three phases and 45 or 52 at four depending on ascending or
descending tie resolution. Both recovered all membership answers.
A learner cannot infer these promises from a successful round trip
on an arbitrary hidden workload. No runtime saving is claimed.

## Record

Sat Dec 19 19:06:54 UTC 2026 Clean CLI and MCP 2bb27f6 Slot 19. aff8235901d4ae63a5a9a40483944310cdc7db3368c4dfc2faf09b2952c23fd0 to 220779940fb0c707233adf349bfc2038c07c75c8529ebef57c15a14134776429
op 3330. Set PYTHONPATH to the saved research/delta-algebra directory
and this experiment in order. Run python3.13 -B -P from Slot on
oracle.py, relations.py, cubic.py, grid.py and panel.py. All five saved
replays matched. Sol unary_author supplied the cubic obstruction and
quadratic single-split test. Cost unknown. Quartic construction, positive
promise cases and experiments by lead.

Guarded edit and explicit sync plus op log. Compared immutable bytes
and modes for 319 retained paths and three additions. Scoped vepo check
via CHECK_CHANGED_FILES ran fmt only with lockfile warning. Direct
331 passed. No Rust behavioral tests this gate. Next discover the entire
partition with unary access and no explicit pair objective.

Evidence manifest SHA-256 02d0e2c5b12806b2647df85057eba74d545aa9bcef1c9d88ea526e45a0c9da46.
