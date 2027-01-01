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
