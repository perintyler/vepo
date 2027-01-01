# Navigate syntax observations through imports and resets

This read-only experiment compiles two pinned Vepo source projections. It addresses legal mixtures, computes how many states can ever be distinguished, and advances a fixed batch of cached answers after edits without retaining the original mixture. It uses the lexical rule in ATOMIC_ORDERS.md and the terminal-spelling observer in MIGRATION.md. Run from the repository with CPython 3.13, assertions enabled, cc and the two pinned Cargo parser archives in trace_model.py.

    python3.13 -B research/possibility/state_navigator.py --pair 021 --catalog
    python3.13 -B research/possibility/state_navigator.py --pair 021 --names fixture --actions +5 -5 +55 -55 +3 -1
    python3.13 -B research/possibility/state_navigator.py --pair 021 --rank 42 --names fixture --shared
    python3.13 -B research/possibility/state_navigator.py --all

Each signed action addresses a one-based group in the catalog. A positive action imports the newer version and all prerequisites. A negative action resets it and every dependent to the older version. Both are idempotent. Source rank starts at zero and orders legal bit vectors lexicographically, group one first, older before newer. The default is the older endpoint. Omit names for every query, or pass the flag alone for an empty workload. Names are declared spellings called from newer CLI Rust files.

## Reading a run

On 021 there are 29,201,850,157,265,588,224 legal states and 792,150,883,172,480 states distinguishable by some full-catalog experiment. The initial fixture answer at source rank zero needs one additional bit to support all future edits. The shared tag uses 39 bits and can be chosen before knowing the batch. The worst answer-specific tag over all states and batches needs 38 bits.

- The top-level future count uses the full catalog. The run's future count uses the requested names.
- In read and values, bit zero denotes group one. Read identifies the groups whose versions affect local records along this traversal. Values identifies the selected newer versions among those groups. With the shared model and workload these masks represent the exact observed answer. A matching source reproduces every visited record and hence the whole traversal by induction. Every differing read bit changes at least one such record.
- Tag is a dense integer in the stated alphabet. Tag bits measure additional state beyond the answer. They exclude the shared grammar, indexes, parser, workload identity and JSON representation. Keys must stay bound to this model, workload and tag policy.
- Endpoint maxima are exact worst answer-specific alphabet sizes over all batches at each endpoint. Worst range brackets the maximum over every source and workload. Equal endpoints of the range certify that maximum. A gap is unresolved.
- Work counts selected construction and query operations. These counts do not measure wall time. The bounded algorithms can refuse an input. The observer includes parse recovery, ambiguous names and cycles. It makes no claim about compilation, binding or behavior.

## Why it works

After collapsing mutual prerequisites, legal sources are downward-closed sets of groups. For a group p, compare each pair of legal states differing only in p. A root sees the change exactly if it reaches a name with a changed local record. The two traversals agree until the first mismatch. Compute reverse reachability with literal guards and reduced ordered decision diagrams. Force prerequisites on and dependents off, then test both outcomes under residual legality.

A group is essential to a batch if some requested root sees it on some legal edge. Future equivalence is agreement on essential groups. A common action preserves this agreement. Two states agreeing there can be joined through their intersection by undetectable flips. Conversely, take any visible edge X to Y adding p. Reset every group outside Y, then import X. The state lands on X or Y according to its original p bit. This exposes any disagreement on p. Projected legal configurations are exactly the ideals of the induced order, since downward closure extends every projected ideal.

A current answer fixes some bits. Close the known ones downward and known zeros upward. Each distinct projection on the remaining essential groups must receive a separate tag because some future action sequence distinguishes it. Every such ideal extends consistently. For a shared tag, store the projection on groups with at least one root that sees some but not all edges of that group. This is minimal for a fixed summary supporting every workload. The empty workload makes tag equality persist through all common edits. Merging states differing on such a conditional group would allow transport first to a hidden edge, then to a visible edge for the same query, defeating prediction.

Session.advance reconstructs a compatible ideal from observed ones and the decoded tag, verifies the cache, applies one edit and recaptures the same workload. It does not assume an unknown bit stayed at a particular value in the actual source. It can traverse a large graph after each edit.

For the global bounds, a desired set of essential bits must remain free. Take every query that forces none of those bits. Each desired bit needs at least one such query that can see it somewhere. If one fails, shrink a conflicting set and branch on which member to omit. Count ideals by component splitting and inclusion or exclusion of a pivot. Using only roots that always see the bit as known constraints relaxes the problem and gives the upper bound. The endpoint computations use the exact forced sets. All counts can require exponential work in less structured families.
