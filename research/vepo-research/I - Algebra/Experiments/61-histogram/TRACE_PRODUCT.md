# Recover independent choices from exact output counts

    from trace_product import factor_counts

    s = {(): 1, ('a',): 2, ('a', 'a'): 1}
    left, right = factor_counts(s, {0: 1, 1: 1})
    assert left == right == {(): 1, ('a',): 1}

Supply a nonempty dictionary of tuple words with positive integer counts and
a nonempty histogram of token lengths of the proposed right factor. Tokens
must be immutable and hashable. Each path contributes its count, even if
another choice produces the same word. Return None for an infeasible
histogram. The empty tuple represents an empty output.

This preserves exact multiplicity under independent concatenation and
addition of alternatives. A set with all counts one requests unambiguous
reconstruction. Ignoring collisions changes the problem. Original choice
identities, shared choices, costs and execution failures are outside the
model. The method checks a given histogram. Finding one can require search.

## Why one histogram determines both factors

Let S = P Q and let B be the length histogram of Q, with maximum q. Define
D to remove one trailing token from every word, dropping the empty word
entirely and adding counts for coincident results. Then

    D^q S = sum over j of B[j] D^(q-j) P.

Each Q word disappears completely. Its length alone determines how much
of P is removed. The term B[q] P has positive multiplier and the other
terms shorten words. Solve from longer prefixes to shorter ones, dividing
by B[q] and rejecting negative or nonintegral counts. Reverse the words and
use the recovered histogram of P to recover Q. Verify every output by
summing products over its split positions. Equality of total counts rules
out any additional word.

Trie paths support both passes and verification. Fixing one word of the
other factor embeds each factor support injectively into the output without
decreasing lengths. Reject a candidate exceeding that size. The algorithm
uses expected linear space and arithmetic operations in the explicit token
and word counts plus histogram size, assuming constant-time token hashing
and equality. Integer bit costs depend on the counts.

Run python3.13 -B -m unittest -v test_trace_product with this directory on PYTHONPATH.
