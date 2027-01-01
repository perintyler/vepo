# Compare exact counts from independent binary edits

    from binary_normal import normalize_binary

    left = [('', 'abab'), ('', 'ab'), ('a',)]
    right = [('a',), ('', 'ba'), ('', 'baba')]
    assert normalize_binary(left) == normalize_binary(right)

A stage lists one or two alternatives. A word is an iterable of immutable
hashable tokens. Each independent path counts once, even when many paths
spell the same word. Equality of normal forms is equivalent to equality
of all output multiplicities. This equality survives independent stages
on either side and addition of alternative families. It loses identity,
shared choices, costs and execution behavior.

The result is a tuple of menus. Each distinct menu is a frozenset of
tuple words. A repeated empty word is represented by ((), ()) and doubles
all counts. No token ordering or enumeration of outputs is needed.

## Laws

Factor out each common prefix and then any common suffix still available.
Split fixed words into letters. This leaves two kinds of binary choice.
One is optional, with one empty word. The other has two nonempty words
with different first letters and different last letters.

Move a fixed letter left across a preceding optional word if it matches
the first letter of that word. Rotate the optional word by one letter.
Adjacent optional words that commute are powers of the same primitive
word. Sort those powers by length. Move duplicate counts to the start.

These rules are complete under exact path counts. One way to see the key
obstruction is to view a pair of alternative words as an edge between
them. Appending a common continuation gives a translated edge. Two
different first pairs with noncommuting ratios in the free group generate
a forest of such edges. A finite nonempty equality would have a leaf
with just one uncancelled contribution. For powers of one primitive word,
ordinary one-variable polynomial factorization recovers the exponents.
This argument needs multiplicities. A support-only comparison is different.

## Cost

Group powers with a shared primitive root and rotate the entire group with
one index update. An input letter can move across several groups, but two
neighboring groups cannot cross together for as many consecutive letters
as the sum of their periods. Otherwise the periodicity theorem would force
their primitive roots to be equal. A separating literal stays between them.
Thus the algorithm takes linear work and space in explicit tokens plus
stages under constant-time token operations.

The result minimizes total stored token occurrences among equivalent
programs in this class. It does not minimize menu or instruction overhead.
Run python3.13 -B -m unittest -v test_binary_normal with this directory on PYTHONPATH.
