# Recover independent binary choices from a graph

Call `factor_graph.factor_binary(graph, start, final)` on the forward positive integer path graph format of `trace_verify.index_paths`. Every edge emits one hashable token. It returns the canonical form from `binary_normal.normalize_binary`, or None when the counts cannot be realized by such a product. Repeated outputs count with multiplicity. No markers, per-choice labels, or bound on overlap are needed. Empty families are invalid. Limits on synchronized pairs and steps cover index construction only. Overflow is inconclusive.

For example, a chain emitting two a tokens with terminal weights 1, 2, 1 including the start recovers two independent choices between empty and a. Changing the weights to 1, 1, 2 preserves support and total mass, and destroys that representation.

The algorithm follows a longest word and proposes right factors from forced letters, length gaps and boundaries of suffix classes. The free-group obstruction behind binary normalization ensures that removing the longest available optional binomial is complete even when some shorter signed divisors would be unsafe. Exact identities for each removal are checked using a single Gram matrix of equal-labelled paths. A final constant check certifies the entire product. Arithmetic work is at most cubic in states plus edges, with polynomial bit sizes.

The observer counts final token strings in independent concatenation and multiset sum contexts. This does not establish equality for effects, guard dependencies, provenance, resource usage, failures or selection by named branch. Experimental implementation only.
