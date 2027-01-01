2026-12-19T18:34:41Z

# Independent paper challenge

The common-order equality holds. The argument also gives a local sufficient condition for conflicting orders and an order-independent boundary when there is at most one more unresolved path than the residual stopping-vertex bound. The unrestricted equality remains open in this note.

## Residual problem and lower bound

Delete known successful dependencies from each path and truncate it at its first known failure, if any. A path ending at an already known failure or terminal has a free ending. Discard resolved paths. An unknown terminal remains an eligible stop. Let K be the maximum number of distinct unknown stops that occur on the residual paths in any consistent assignment. Stop records are independently informative by assumption. For any realizing assignment, each of its K distinct unknown records must be fetched, and a singleton query exposes at most one such record. This proves the lower bound, including at the initial state.

Suppose a query returns a new stop r. Fix the successful prefix and the status of r as reported. Every completion maximizing the new residual potential extends to the original residual state under those observations. The queried path witnesses r in that extension, and r is distinct from every new residual stop. Therefore the potential decreases by at least one. The only branch needing a choice of path is a response at a free ending.

## Shared order and a local extension

Under a shared total order, choose a path containing the last reachable unknown vertex q. If the query returns a free ending, all its unknown vertices succeed. Take a maximizing completion in the new residual state. Change q to failed while preserving every other chosen status. The queried path now witnesses q. Every surviving unknown stop z precedes q, so no witnessing prefix for z can contain q. This gives at least one more old unknown stop than the new residual potential. If q is an unknown terminal, the free-ending branch is impossible. By induction the strategy uses at most the initial K queries.

The same free-ending argument applies without a common total order whenever the chosen path contains a dependency q such that q occurs before no remaining unknown stop on any candidate witness prefix after success of that path. In particular the argument applies if the residual dependency precedence relation has a sink among the reachable unknown vertices. This is a sufficient condition for the current step. A directed cycle by itself neither yields a counterexample nor defeats a query returning a new stop.

## Boundary with K+1 unresolved paths

Assume there are exactly K+1 unresolved paths. At least one path gives a drop in every branch, even with conflicting orders. Otherwise every path must have a free-ending response that leaves K unchanged, since a new-stop response always gives a drop. For two distinct paths i and j, take maximizing residual completions after their respective free-ending responses, and extend each to the current state. Call their sets of unknown failures F and G. In these completions the K unknown stops use precisely the other K paths, one stop per path. Path i has a free ending under F, and path j has a free ending under G.

Now take the union of the unknown failures. Regard an unknown terminal as selected in every completion and each free ending as outside the selected set. A path that had an unknown stop under either completion still has one under the union. Thus every path has an unknown stop. If two paths stop at the same selected vertex under the union, that vertex belongs to at least one of the original selected sets. It was already the first selected vertex on both paths under that original set, contradicting injectivity. Hence the union gives K+1 distinct stops, contradicting K. When the path count is at most K, querying all remaining paths already meets the bound.

This proves the full adaptive bound when the initial path count is at most K+1. In fact any state with N unresolved paths and potential strictly below N can save at least one query. Induct on N. If the potential is N−1, use the safe query just proved. If the potential is at most N−2, use any query, since revealing information cannot raise the potential. In each case the new potential is at most N−2 and the remaining path count is at most N−1. If at most N−2 paths remain, query all of them. If exactly N−1 remain, invoke the induction hypothesis. The base case with one unresolved path and potential zero is vacuous, since an unresolved path can exhibit an unknown stop. With K+2 or more paths the injectivity premise can fail, since a completion attaining K can have duplicated first stops on different paths.

## Boundary at potential one

Potential one implies the residual words of unknown vertices form a chain under the prefix relation. Remove repeat occurrences within a word, since reaching a repeat certifies success at its first occurrence. If two words diverge at distinct next unknown vertices, their common prefix can succeed and both divergent vertices can stop, witnessing potential at least two. Thus a longest residual word contains all others as prefixes. Querying it resolves every path. This applies with any number of paths and without a shared total-order assumption. An unrestricted counterexample therefore requires at least two simultaneously observable unknown stops and at least two more paths than that bound.

Paper reasoning only. No enumeration, code, build or timing run. Inference cost unknown.
