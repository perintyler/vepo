# A reusable exact index for stripping verified choices

An acyclic weighted graph emits one token per edge. Initial, edge and final weights are nonnegative integers. Each word counts the sum of products along all paths spelling it. The observer preserves these counts under independent concatenation and addition. It discards path identity. To test a final independent menu, return an exact residual on success, reject a provably impossible product, or abstain. Menus have one or two distinct words.

Write v(w)=α M_w for the row of path weights after reading w and f for the final column. Precompute b=∑ v(w) and G=∑ v(w)ᵀ v(w) by single and synchronized path propagation. This is the forward-space representation of [weighted automata](https://arxiv.org/pdf/1302.2818) with a Gram matrix for exact squared comparison. In particular fᵀG h is the inner product of the two output series. All following changes affect only f, so the same index works for later divisions even with signed internal weights. The precondition is nonnegative integer **word counts**, maintained by successful division.

A suffix u is compulsory iff b M_u f=b f. Strip it by replacing f with M_u f. For suffix-incomparable options u,v use the norm of M_u f−M_v f under G to test equality, and test that the mass of either is half the original. These two suffix classes are disjoint, proving sufficiency. For comparable options u,ru first require u and strip it.

## Sharp span boundary

For nonempty r decompose words uniquely as x r^k for x not ending r. For each x the counts s_k must have alternating sum zero, since s_k=p_k+p_(k−1) for the unique candidate quotient. This cancellation is sufficient for signed polynomial division. When the largest and smallest occupied indices differ by at most two, write the three counts starting at the first as a,m,b with zero padding. Cancellation forces m=a+b and quotient counts a,b. Thus the nonnegative factor exists. Span three already realizes the lower bound in 63, with four layers A,T,T,A at equal-length base words followed by zero through three copies of r. Equal-length bases cannot share a fiber, even if they themselves end in r. Both (1,0,0,1) and (1,1,1,1) cancel. Only the latter admits a positive quotient.

Put M=M_r and g=(I+M)^(-1) f. Then v(x)g gives the alternating total starting at any x. Its squared sum over roots is

    gᵀGg − (M g)ᵀG(M g) = fᵀG(2g−f).

The subtraction removes exactly nonroots, and M g=f−g. A nonzero value proves impossibility. Test span by

    fᵀG M³ (I−M)^(-1) f.

This sums products S(w) S(w r^k) over all w and all k≥3. Even signed representations have nonnegative summands by the word-level invariant. Thus zero proves span at most two. The output vector f−g then represents the nonnegative quotient by alternating backwards from longer words. A failed span test with cancellation yields unknown. Sol independently verified span, recurrence and synchronized checks. The two inner product identities avoid a separate suffix automaton and a growing support graph after successive divisions.

For graph size N, synchronized storage and work are O(N²) assuming constant-time token operations and counting arithmetic operations. For a fixed residual, project fᵀG once. This linear-size row suffices for all trials of optional blocks r with u empty. Reverse substitution with one column per position in r solves the two recurrences in O(N |r|) work. No dense transition product is formed. The saved code uses sparse rows and configurable synchronized work limits. Repeated division reuses G and recomputes projections at new residuals. Counts have arbitrary precision. These are arithmetic bounds, not constant-cost bit claims.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6, Slot 19. Guarded op 3191 from ada739d87c6fa2bce37984c5c2eeb04b8b127be939d9a8cf5550a46dc54c045d to ce7bc342e4edca539b597c8b2fc3fc8ad369e64eef924f46c501d9799ba42de1. Sync, MCP digests and CLI byte/mode checks verified 122 unchanged and 3 additions. CHECK_CHANGED_FILES scoped vepo check to additions, formatting only with lock advisory. With PYTHONPATH pointing to Slot research/delta-algebra plus 50-anchors, 62-series and 63-ambiguity run python3.13 -B -P -m unittest -v test_trace_verify test_trace_product test_trace_triple test_trace_pair test_trace_plan (22 passed), and python3.13 -B -P on check.py, hard.py and panel.py. Compare saved.txt, hard.txt and replay.txt.

41,511 direct fiber checks including all nonzero binary support sets through length three with r=0. All classifications agreed. 24 abstentions on these sets, 12 feasible and 12 infeasible by explicit 61. Abstained on all 132 additional SAT controls of 63, of which 118 had impossible products.

All 71 Git-derived proposal graphs from 62 were peeled to the empty output. 4,072 singleton steps, 103 isolated pairs, 84 optional pairs, 8,518 endpoint residual checks and no abstentions. On reflection this complete coverage is guaranteed. Prior gap choices with compulsory following anchors are prefix codes by 50. Their product is prefix-free, so before an optional event each fiber has at most one prior supported word. After appending the optional event and stripping its marker the span is one. These were supplied boundaries. No discovery or behavior-preserving software execution claim.

The shared index visited 5,179 state pairs and used 10,574 synchronized steps. A control rebuilding the same index after the first branching stage at every subsequent branching step repeated 30,928 extra steps over 14,265 additional pairs. Counts exclude costs of creating proposal graphs. Single and optional passes and diagnostic point queries incurred 391,629 reverse edge visits, 4,956 repeat edge visits and 168 projected entries. The rebuild comparison measures only index work and says nothing about total speed vs building smaller trimmed graphs. Next remove all supplied boundaries.

Evidence manifest SHA-256 2c2614e3c47cc04eed226e94838912e8564470dc2d1f37123b52eb69ca4e96f1.
