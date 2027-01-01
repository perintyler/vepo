# Optimal migration of a spelling dictionary

Run from the Vepo Slot with Python 3.13, a C compiler and the two cached Cargo archives pinned in trace_model.py.

```sh
python3.13 -B research/possibility/spelling_schedule.py
```

The script reads the Git revisions 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf through Vepo. It verifies the complete Rust projection digests before parsing. Only the local grammar reader is built. Source data stays inert.

## Result and contract

Consider all 2^642 dictionaries formed by switching individual name presences between these revisions. Each dictionary admits an optimal single-byte membership algorithm for the fixed newer workload. Let B(k) be the minimum weighted probe count across dictionaries at distance k from the older one. The smallest possible peak excess over B(k) while applying all changes once in some order is **287 probes**, across the whole weighted workload. The order in spelling_order.json first attains that peak at step 591. The lower certificate excludes 286 independently of the order.

* Take direct root function items without local tree-sitter errors. Keep ordinary ASCII names unique at their path, then union those spellings across paths. Methods and nested functions are excluded. Keys number 1161 then 1763. Common keys are fixed. Every changed key witnesses a distinct Boolean membership decision.
* The 90541 queries count every ASCII identifier immediately before an opening parenthesis allowing horizontal space, including declarations, methods and comments. This is a lexical workload. The theorem concerns exact membership in these name sets. It makes no claim that arbitrary code edits compile or that a given occurrence resolves to a declaration.
* Length dispatch is free. A decision tree may read one chosen byte per step, adaptively, and must answer correctly for every byte string. Scores count queries to input bytes with multiplicity. Reoptimization is free at each step. No timing, preprocessing amortization or deployment claim.

## Computing the optimum at every budget

1. Every accepted name requires all its bytes. Changing an unread byte to a non-ASCII value would preserve the transcript while changing membership. Repeated probes never improve an optimum. For negatives track compatible keys and weighted negative rows by bitsets. A tested column is constant on their union. Any such column can be deferred to final verification. For each splitting column pay current negative mass and solve mixed children independently. Surviving mass bounds the remaining cost from below. When no sampled negatives remain, complete all unread bytes on compatible branches. When keys run out, reject.
2. For each length, condition on the first position. Each resulting byte class needs only its own optional bits. Tabulate its remaining cost for every local assignment using the preceding recurrence plus positive cost at the remaining length. Sum selected child entries plus the first probe on all inputs for a nonempty dictionary, then minimize over columns. Empty dictionaries cost zero. Length-only tables would use 1267358695 assignment rows. This decomposition uses 72969 conditional rows with at most 12 optional names in each local scope. The solver visits 55492 mixed states. These figures count representation and solver work separately.
3. Each switch belongs to one byte class at the chosen column. Minimize each class table by exact number of changes relative to old. Combine classes by min-plus convolution. Retain unused flags with a zero-cost choice at every possible count. Include the empty dictionary separately when attainable. Minimize across possible first positions, then convolve over lengths. This gives B exactly by restricting any optimal tree and, conversely, assembling independent child optima. See [optimal tree DP](https://arxiv.org/abs/2007.12652) and [bucket elimination](https://ics.uci.edu/~csp/R48a.pdf).
4. For a particular policy use Dictionary.choose(keys) and pass its selected first position to lookup. Bits index table.words. Starting from table.old, toggle the bit table.index[word] for each spelling changed at that length. The replay verifies every label and executes the changed length's lookup on all sampled strings, retaining the other lengths' verified scores. The endpoint totals are 226398 and 276166.

## Why a better order is impossible

Read any putative order backward, undoing one change at a time. In the first 100 reverse steps project separately onto lengths 5, 6, 7 and 8. At step d with local undone set S the remaining lengths must have undone d minus |S| changes. Replace their cost by the independently optimal cost at that count. Keep a local state only if this optimistic total is within B(642-d) plus 286. The next projected move either keeps S or adds one undone flag. Mark reachable masks from the finish, then keep only those that can extend to step 100. Every true schedule survives both tests.

Now track all four masks together for the first 28 reverse steps. Advance at most one mask each step. Require each mask to be in the corresponding layer retained above. Recompute the minimum for all untracked lengths at the remaining count and test the total again. These are necessary conditions even if the untracked minima come from inconsistent schedules. The joint set has 618 entries at step 27 and is empty at step 28. Integrality establishes the bound. No width-limited heuristic or fixed prefix is used for exclusion.

## Limits

For comparison, on the newer dictionary a forward byte trie uses 309364 probes, immediate rejection greedy 276171, two-step rejection and the optimum both 276166. Optimizing the change order is a different objective. Forward and reverse exact marginal greedy schedules peak at 2400 and 2446 respectively. These comparisons come from private experiments symbols411 and margins414.

Shared prefixes can leave a large conditional table even for a poor root. A single first-byte class with 24 optional keys would exceed the two-million-row guard. Other limits include 200000 mixed states, 150000 entries per joint frontier and 40 million units per main work counter. Exceeding a guard is inconclusive. Use trusted pinned inputs.
