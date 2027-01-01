# Factor counting graphs without expanding the outputs

Let S be the nonzero path-count series of an acyclic finite automaton with nonnegative integer transition and boundary weights. Words can include empty. Given a length histogram B with positive integer masses, ask whether finite word multisets P,Q over nonnegative integers satisfy S=P Q and histogram(Q)=B. We observe literal output counts, including all collisions, under independent concatenation and sums. No trace identity or cost observer.

**Theorem.** The problem is coNP-complete even with B=1+t and unweighted binary acyclic NFAs of at most linear ambiguity. For any fixed bound c on output multiplicities the problem is polynomial, and the two factors, when feasible, have rational linear representations on the same transition graph. These representations may have signed boundary weights. We do not assert they are small positive generators.

## Projection and verification

Write S(w)=α M_w β with square matrices of dimension d in a common strictly upper triangular order. Let M be the sum of the letter matrices. The total count by length n is α M^n β. Divide the length polynomial by B, rejecting inexact division and negative or nonintegral quotient A. Lengths exceeding d−1 can be rejected directly for B.

The trim operator of 61 acts on β by M. If q=deg B, the only possible left series is represented by replacing β by

    (∑ B_j M^(q−j))^(-1) M^q β.

This inverse exists since M is nilpotent and B_q>0. Analogously replace α by α M^p (∑ A_j M^(p−j))^(-1) for the right factor with p=deg A. These have the required length histograms because summation by length commutes with trimming and the same triangular equations hold there. Inverse coefficients up to degree d−1 use denominators dividing powers up to d of the leading mass, with polynomial bit sizes by the recurrence. Counts and matrix products over words of length O(d) also have polynomial bit sizes.

Test S=P Q over rationals. After reading a prefix w keep rows x=α M_w and y=∑_{uv=w} P(u) α' M_v where α' is the right initial row. Initially y=P(empty)α'. On letter a update x to x M_a and y to y M_a plus the new left coefficient times α'. These are linear updates. The difference is (y−x)β. Check zero on a basis of reachable rows. If multiplication works, any remaining obstruction is a negative or nonintegral factor coefficient, witnessed by a word of length <d. This proves coNP membership. The method uses the [rational weighted automata forward space](https://arxiv.org/pdf/1302.2818) and the additional prescribed histogram inversion.

For fixed output bound c, each positive factor coefficient must be at most c by pairing with any positive term of the other integral factor. Conversely verify each rational candidate lies in {0,...,c} on every word. Lift a reached row to all monomials of degrees 1 through c+1. Letter transitions act linearly there. The falling factorial of the output through root c is a linear functional on the lift. It vanishes exactly on the desired integers. Expand successors of actual rows with independent lifts only. Checked rows still represent real words. A zero result on their span suffices by invariance. There are at most binomial(d+c+1,c+1) basis elements. Exact elimination is polynomial for fixed c by minor bounds. The prototype checks the input cap separately.

## Unbounded multiplicity

For a CNF on n variables, let U count every binary assignment once and L count how many clauses each assignment violates. Take z to be one fixed bit and set

    S = U + L z + L zz + U zzz.

Use common-length assignment scanners, one path family per violated clause, requiring exactly its falsifying bits and leaving other positions free. The four components have disjoint lengths. Acyclic unweighted NFAs with multiple initial states suffice, with ambiguity at most the larger of one and the clause count. A single start can be implemented by consuming the first bit into disjoint branches for n≥1. Add unused variables if needed for ambiguity linear in n.

With terminal histogram 1+t, longest words force Q=empty+z. Multiplication is injective by comparing shortest differing terms. Its unique signed left candidate is U+(L−U)z+Uzz. This has nonnegative integer coefficients exactly for unsatisfiable CNF. Thus this is a reduction from UNSAT. Two fresh forced variables, each with a unit clause, can make mean failure count at least one so length division succeeds on both outcomes. This optional strengthening is by proof. Independent Sol review confirmed the binary reduction and upper bound. The obstruction is positivity after algebraic reconstruction.

## Checks

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, Slot Delta ada739d87c6fa2bce37984c5c2eeb04b8b127be939d9a8cf5550a46dc54c045d. With PYTHONPATH pointing to Slot research/delta-algebra and experiment 50-anchors run python3.13 -B on tiny.py, cnf.py, large.py and panel.py here. Compare tiny_v1.txt, cnf.txt, large.txt and panel.txt. First attempt series_v0.py used the opposite direction to act on the final vector. error.txt preserves its failure on a one-word positive. Corrected series.py acts via the transposed adjacency in the row-based helper.

All 2,186 nonzero binary series through length two with coefficients at most two, each with two profiles, plus 500 seeded trials. All 4,872 verdicts matched the explicit oracle, 100 feasible, 4,467 rejected at histogram division, 295 failed product equality, ten failed coefficient range. Testing one less than actual maximum always detected the cap violation. 256 two-variable CNFs checked with literal assignments and the explicit solver. Of 91 satisfiable instances, 56 still had a feasible histogram and product over signed counts. This is why positivity needs its own test.

Two controls with 96 independent sites, fixed choices 0 or 1 and variable choices 0 or 10, each had 2^96 distinct outputs. The supplied second-half histograms were accepted with respectively 1,344 and 43,056 sparse edge visits, 676 and 1,012 observed rows. Pinned earliest-anchor proposals from 50 on 71 Git pairs had 5,236 input states, 4,588,932 distinct outputs summed within cases, largest 4,194,304. All second-half profiles recovered, 64,999 edge visits, 35,118 monomial entries generated, 18,848 row observations, 1,168 elimination updates. Counts exclude graph construction, arithmetic bit costs and histogram selection. These are constructed splits on real edits, not discoveries of unknown decomposition. No timings or avoided-build claim. Next determine the exponent dependence on ambiguity.

Evidence manifest SHA-256 a925619820c8260104e294fd1d683b9daa50e852c54d65a4eba4e9910d8076a6.
