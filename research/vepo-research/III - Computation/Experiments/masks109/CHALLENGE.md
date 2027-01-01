2026-12-19T16:19:16Z

# Independent challenge to the simultaneous mask condition

Let a mask be the set of absent candidates. Assume known n and d, a list of d distinct candidates per observer, named first-missing labels, and arbitrary independently unknown fixed payloads for every label and the terminal response. The target is exact identification of each order and all its payloads. Count distinct masks. Repeating a mask does not change a response in this model.

## Exact universal condition

A fixed family works if and only if for every d-subset S it realizes each trace T ⊆ S of size at most two, where a mask M realizes T when M ∩ S = T.

For necessity, fix S. If the empty trace is missing, the terminal payload is unobserved. If trace {x} is missing, place x last. Its payload is unobserved. If trace {x,y} is missing, put x and y in the last two positions and compare the two orders that swap them. A mask hitting the common prefix reports the same prefix label. Among the remaining masks, only one containing both x and y can distinguish their orders, and that mask would have trace {x,y}. Give the alternative the same payload per label. The argument does not require payloads to encode ranks.

For sufficiency, the singleton traces expose every label and its payload, so the distinct nonterminal labels seen recover S without knowing which masks were singleton traces. The empty trace exposes the terminal payload. Given S, find a mask for each pair trace, and read its first-missing label to compare the two elements. All those comparisons determine the order. This covers d = 0 and d = 1 with the nonexistent trace sizes omitted.

## Adaptive simultaneous lower bound

For d ≥ 3 and each S, make one observer per unordered pair of S whose final two entries are that pair. Choose the final entries so every element of S ends some list. Orient a cycle through S toward its successors, give the corresponding cycle-edge observers their designated final entries, and orient the remaining pairs arbitrarily. For d = 2 use both orders. For d = 1 or 0 use the unique order on S. Thus it suffices to have one observer for each S when d ≤ 1, two per S when d = 2, and binom(d,2) per S when d ≥ 3. Any extra observers can duplicate existing inputs.

Consider any exact deterministic adaptive algorithm on this fixed hard ensemble. If its realized masks omit a required trace, alter the designated observer alone, changing its unobserved payload or swapping its final pair as above. All other observers remain fixed. By induction every query choice, joint response, and stopping decision is the same on the altered ensemble, despite different correct outputs. Independence permits that single-observer alteration even when it creates a duplicate order. Consequently the realized family must itself be universally valid. The matching nonadaptive upper bound uses a smallest valid family. This also gives the lower bound almost surely for a randomized algorithm that terminates and is correct almost surely on every input. Fix the hard ensemble and one altered input per trace. Their finite intersection of probability-one correctness and termination events allows the same argument for each random tape in that event. These arguments do not establish the same optimum for positive error probability or for fewer observers.

## Bounds and a dense exact case

For d ≥ 2 any mask with k absent candidates realizes exactly binom(k,2) binom(n−k,d−2) pair-trace requirements among all d-subsets. The count of required pairs divided by the maximum of this quantity over k, rounded up, lower-bounds the optimum. A fixed S also forces at least 1+d+binom(d,2) masks by itself. All global masks of sizes zero through two are a matching design when d = n. For sparse d ≥ 2, independent masks including each point with probability 1/d give each required trace probability at least 1/(4d²). This follows from (1−1/d)^d ≥ 1/4 and p/(1−p) = 1/(d−1) ≥ 1/d. With R = binom(n,d)(1+d+binom(d,2)), more than 4d² log R masks give positive probability of covering every requirement by the union bound. Duplicate draws may be discarded.

For n ≥ 5 and d = n−1, the exact optimum is 1+binom(n,2). The empty mask and all global two-element masks cover the traces. For a singleton trace, pair its element with the sole point outside S. For the lower bound, if a design leaves out r of the global two-element masks, each omitted pair P forces all n−2 triples P ∪ {z}, because those are the only remaining masks realizing trace P on S = [n] ∖ {z}. Each triple can serve at most three omitted pairs, so the design has at least binom(n,2)−r+r(n−2)/3 ≥ binom(n,2) masks of sizes two and three. At least one other mask, of size at most one, is needed for an empty trace.

Paper-only review. No builds, simulations, native observations, fault transitions, or fresh execution probes. Inference cost unknown.
