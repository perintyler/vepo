Fresh Sol whole87. Asked for tight bound in Boolean file model from observing w distinct bits on one root trace. One proof, no tools, cost unknown.

The tight lower bound is w+1. Starting with a row whose root trace reveals w bits, flip each of those bits individually. Each modified trace first differs at the query that reveals the flipped bit. Flips first revealed by the same query produce distinct answers to that query. These w traces and the original trace therefore require w+1 rows.

For tightness, query the bits in order and stop at the first 1. The all-zero row and the w rows with a single 1 realize every trace, including traces rooted at any suffix of the chain.
