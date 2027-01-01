# Transport named decisions

Pass ordered stages to `branch_map(stages)`. A singleton emits fixed text. A pair consumes one bit, in order of pairs, with zero choosing the first arm. Tokens are hashable. Keep the exact arm order when using the result.

For indexes P and Q, `P.transport(Q)` returns None if the programs disagree on the multiset of outputs. Otherwise the result maps each source bit i to a pair (j, f). Set destination bit j to source bit i XOR f. The resulting word is identical on every assignment. Any assignments may be correlated or restricted by later decisions if the same map is used. This includes time-varying selection policies over bit vectors. It excludes effects of visiting the menus themselves.

`P.accepts(Q, mapping)` checks any proposed signed permutation. Pass an iterable of integer pairs, one per source bit. Requiring identity checks preservation of the exact existing bit interface. For equal normal forms the roles encode every possible mapping. Unused bits can be permuted and negated freely. Match each other role only to the same role, preserving the arm names. Mappings need no output enumeration. To adapt a plan returned by frame_binary, index both ordered plans and retain the mapping alongside the optimized plan. Mapping storage is additional to the cost minimized by frame_binary.
