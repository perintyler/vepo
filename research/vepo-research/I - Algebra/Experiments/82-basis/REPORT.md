# Learning independent edits from output words

`learn_once(names, observe)` recovers a fixed-order plan with at most
one pair per name. Only full word queries are available. The order,
word boundaries, fixed text and arms can all be unknown. Input bits
are independent and a read-once realization is promised. An oracle
outside this promise may pass these queries and differ elsewhere.

## Three batches, at most 6k+2 distinct observations

Query all-zero and single flips. Output length is affine in the bits,
so orient every name to a shortest baseline assignment. Query its word
W and all single flips W_i. Ignore inert names. Let p_i be the common
prefix length with W, e_i the length of W minus common suffix length,
and d_i the nonnegative increase.

In any realization the interval for i starts by p_i and ends at or
after e_i. Conversely place it at the current cursor c through
f=max(c,e_i), with replacement W_i[c:f+d_i], provided c≤p_i.
Advance to f. A given order works for these singles exactly when
e_i≤p_j for every preceding i and following j. The cursor is the
maximum e among earlier names, starting at zero.

For each pair, force the sole feasible order if unique. Otherwise
construct both double-flip outputs locally by this scheduling rule.
For each i, partition ambiguous j by the direction of lexicographic
change when moving i left past j. Drop ties. Use any fixed total
order on the tokens. For each of the two groups S query S and S+i,
relative to the shortest baseline. This finishes the observations.

## Decoding

Maintain a prefix of a feasible hidden order with the correct entire
function. Consider i with all forced predecessors placed. It can be
moved immediately after the prefix while preserving feasibility.
For each group predict the S+i output in this moved order by splicing
the replacement into the S output at the current cursor, offset by
the length increases of already placed members of S. Accept i when
both predictions agree. Update cursor, offsets and forced constraints.

To justify this, after orienting the inputs set g_i=W_i W⁻¹ in the
free group on the tokens. The output on any subset is its ordered
product of g_i times W, by cancellation of intervening baseline
prefixes. Thus placement within a feasible order is immaterial.
An adjacent swap of active i,j in a feasible context has the same
lexicographic direction as the isolated double flip. Both schedules
have the same cursor before and after these two names. With all other
bits at baseline the two interior words are surrounded by the same
prefix and suffix. They also have equal length. Activating any other
bits changes only that shared context. When one swapped bit is off,
the product is unchanged. Ties commute on every assignment.

As i moves to the proposed position, each group probe therefore
changes strictly in its own direction for every crossed member of
that group. The other crossings have no effect on this probe. Both
predictions agree exactly when all crossed names commute with i.
The original next name always qualifies. Induction gives an equivalent
full order, then the schedule and orientation recover the arms.

The implementation still does quadratic local pair analysis. For
maximum output length D the expected work with constant token
operations is O(k²(D+1)+D+1), space O(k²+kD+D+1). The observation
bound concerns calls to the provider, independently batchable within
each round. It does not imply linear processing cost.

## Lower bound and two-round alternative

For deterministic exact reconstruction Ω(k) is necessary even with a unary alphabet and known order. The output length can be any nonnegative affine integer form, with constant part large enough to absorb negative coefficients. Answer every query with the same sufficiently long string. Any k or fewer observed rows (1,x) leave a nonzero integral null vector with coordinates bounded by (k+1)! by minors. Choose the original length larger than (k+1)(k+1)! before the interaction. Adding that vector gives a distinct realizable function on the same transcript. Thus k+1 queries are needed in the worst case for unrestricted word length, closing the order of growth.

Independent Sol query supplied a stronger query bound with a more elaborate order comparison. Use the unflipped baseline B and g_i=W_i B⁻¹. For i partition other names by the sign of g_j g_i g_j⁻¹ compared with g_i under a free group bi-order, ignoring equalities. For each of the two groups S ask S and S+i. The latter word times the inverse of the former gives the conjugate of g_i by its selected predecessors. Compare with conjugation by already placed members alone. Any remaining preceding member of that group moves g_i strictly the same way, because conjugations preserve the order. Thus exactly the names commuting with all remaining predecessors pass both checks. This recovers a group-product realization in **two batches and at most 5k+1 observations**, without the shortest baseline. [Rolfsen on ordered groups](https://www.math.ubc.ca/~rolfsen/papers/luminynotes/lum.pdf#page=4) describes Magnus ordering. The implemented lexicographic variant avoids power series, at one extra batch. Adjacent commuting factors of actual word plans can be exchanged by the free group argument in 78. In arbitrary orientation a negative length change requires consuming at least its magnitude, so schedule to max(e_i,cursor+max(0,−d_i)). Our earlier insertion prototype (insert.py) was superseded before testing. Compare [Learning Read-Once Formulas with Queries](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/5897.html) on a different output and function class.

## A quarter of the cube separates distinct functions

For read-once word functions, even over any group, distinct functions disagree on at least 1/4 of all assignments. Swapping two noncommuting optional letters attains the bound. The promise matters by 72. Even for read-once words, querying baseline, singles, full and all single deletions can miss a difference. Optional words ab,a,b,ab can exchange the two outside names. Deleting any one input from the full selection is unaffected but selecting the original first and second names distinguishes.

Prove the bound by induction on bits. If both slices of one bit j differ apply induction separately. Otherwise take the equal slice as zero. In the group normalization the baseline and all factors except j agree between the functions by singleton queries. Pairs show every inversion of those other factors commutes. Call the common slice H. In each product the j=1 word is H left multiplied by the conjugate of its j factor by its selected preceding factors. Move the intersection of the two prefix sets to the front in identical order. Every crossed pair is an inversion. The remaining prefixes U,V use disjoint bits. Cancel the common parts. Equality now means

    (V⁻¹U) s (V⁻¹U)⁻¹ = t

where s,t are the two j factors. If every optional conjugation fixes s, this is constant. Else take the first conjugation in application order that moves s. For any settings of all other bits, toggling that one gives distinct results because later operations are bijections. At most half the inputs then agree on this slice. Thus a differing slice contributes at least a quarter of the cube. Sol distance independently validated. On independent uniform samples two fixed distinct proposals therefore evade detection with probability at most (3/4)^m in m probes.

## Checks

Guarded op 3227 from f5c9d77aa68d8a5000323003b92f977ad585c317f6f56d9f1e9322fbd3f23251 to e74331b402ce668c771f4ffbe2a466c4c251ad121889aa640234fc39bb7f7b43. Clean CLI MCP 2bb27f6, explicit sync. Confirmed 167 retained plus three new paths in bytes and modes with MCP digests for additions. Scoped vepo check ran formatting only with lockfile advisory and the direct suite passed 105. As in 80 use saved research/delta-algebra first on provider PYTHONPATH and python3.13 -B -P on oracle.py, panel.py, rival.py, adversary.py. Outputs replayed identically.

* Exhausted 729 triples of empty or one binary letter per arm in all six orders, then 4,000 random plans seed 820 through seven names. 8,374 recoveries, 60,107 requests, 451,338 returned tokens. Compared all 160,866 assignments. 100,000 sampled triple pairs included 30 at exact distance 1/4, none strictly between zero and 1/4.
* Optional fixtures with shuffled input names seed 821. At k=128 distinct optional symbols, 382 observations versus 8,257 even after eliminating forced or commuting comparisons in a pair-only method. Periodic and mixed fixtures used 303 and 323 calls. For 512 commuting optional powers only 513 queries were needed but local analysis still examined 130,816 pairs. Large cases checked on 100 random settings each.
* Git d6036f206787580a4b0f6d8548b43e1579589ecf. Same 71 independent cases from 80. Provider read 1,591 blobs, 48,886,358 bytes. Candidate bytes 1,999,775 and alignment cells 399,992. Input name order shuffled with 822 plus case index. All recovered functions passed 71's exact linked comparison, representing 4,588,932 settings. Learning called the output provider 326 times for 1,183,472 returned bytes, versus 969 calls and 4,467,116 bytes for all pairs after orientation. However rival.py skipped forced and commuting pairs using local placements, matching the learner exactly on every case. Only two online lex comparisons. The real panel supports order pruning. Aggregation's advantage here is demonstrated only by synthetic ambiguity.
* Telemetry 231 MCP and 9,095 CLI operations, no additional failures. Next ask whether black-box reconstruction survives adversarially incorrect outputs.

Evidence manifest SHA-256 c1896a9acd8d0292135809391fa62fa89b62bbced713a73cb1da438b3633ac45.
