Fresh Sol diagram124 proof challenge, one answer unknown cost.

Take F the conjunction of x_i implying y_i for m pairs, variable order x_1,y_1,...,x_m,y_m. Its reduced OBDD has 2m nonterminal nodes. Starting from all ones, the backward recursion may set any subset of the x_i to zero in any order while staying legal. Each step makes the associated y_i irrelevant. After factoring out irrelevant digits, every subset of surviving pairs gives a distinct labeled residual, for 2^m total.

If the cache also identifies residuals under variable renaming, these residuals collapse to m+1 classes, one per surviving pair count. The original permutation count is (2m)!/2^m since each y_i must precede its x_i.
