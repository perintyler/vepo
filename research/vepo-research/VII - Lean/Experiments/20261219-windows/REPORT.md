# When backups exactly measure resilience

19 December 2026. Extends verified Round 13 Algebra (a030b3491f357e6ea1bea49382586b101cd6cceb3d5b61a2a728cc1b07aadbbd) and Round 5 Computation (296fe35d3b3f2b0f74fa2b5d9d7b5661d9f7308467f7627bd1c878356c80d5fd) through the preceding two experiments. Both manifests indexed with the evidence.

## The engineer's test

A schedule assigns one eligible slot to each query while respecting precedence. Ties and unlimited simultaneous queries are allowed. In slot i, let w(i) be both the number of schedules allowed to use it and the price of removing that entire slot. Weights are nonnegative integers. With a reflexive transitive precedence relation and one uninterrupted interval of eligibility per query, the following agree for every natural g.

* Pack g backup schedules. Each schedule uses one unit in each slot it uses, regardless of how many queries it serves there.
* Preserve feasibility after every deletion of total price strictly below g, allowing reassignment.
* For every p preceding q, include p=q, and check that the total capacity from the first eligible slot of p to the last eligible slot of q is at least g. The window is empty when an endpoint is missing or reversed.

Thus the price of the cheapest destructive loss equals the maximum number of backups when a query exists. With unit weights the schedules have disjoint slot sets. With no queries all finite quotas work. Empty slots and empty eligibility are allowed, and g=0 needs no success. These guarantees refer to preset eligibility and whole-slot loss. A changed provider state or a single failed row that affects many future slots needs its own availability model.

## Proof map

All results use namespace Windows. LossPacking.upper injects each destroyed schedule into a distinct lost unit using the cumulative price and local allocation. SparePlans.packing gives the exact equivalence with assignments of times and seats. PairWindows.hit proves the interval test. Place each query at the earliest surviving slot by which all its predecessors have been released. The latest of their window witnesses bounds that placement by its deadline. These are existence results for arbitrary query types and finitely many slots. SparePlans.equality and check are the two equivalences.

CyclicSeats.sweep labels units in time order modulo g. Every interval of weight at least g contains all labels. Each label can run one entire schedule in the slots where it occurs. The coloring fact is elementary, related to the contiguous subsequences in [Colorful Strips](https://cglab.ca/~greg/papers/colorful-strips.pdf). Here the derivation connects losses, multiple schedules with precedence, and log certificates. No priority claim.

## Exact boundary for cyclic assignment

For any success predicate F on loss masks, assume success on a larger loss entails success on smaller losses within the horizon. Thus F ignores out-of-range bits. MinimalLoss.characterization and TwoLabels.exactRule prove that cyclic assignment succeeds whenever the deletion bound permits it for every weight function and quota iff every inclusion-minimal destructive mask is an interval. Equivalently, every failure contains an interval failure. Testing all weights at just two labels forces the condition.

To see necessity take a minimal destructive mask with a missing interior slot. Pick a member on each side. Give each picked slot weight one and the other members weight zero. Off the mask use weight two, except weight three in the gap. Cheaper than two cannot destroy service. The gap puts both chosen units at the same parity, so one label misses the entire destructive mask. This argument permits zero weights. It concerns the prescribed cyclic assignment. With one query eligible at times zero and two and unit capacities at all three slots, two backups exist although cyclic labeling fails. In the prior experiment the gap for even unrestricted packing was unbounded.

## Connection to traces

TraceWindows.meetLaw equates existence of a least certificate for a deterministic response log with closure of its certificates under binary intersections. The observer reads finitely many coordinates on the anchor path, so for each nonmandatory read it suffices to intersect with a certificate avoiding it. No finiteness of the coordinate universe is needed. The three inventories S, S∩T, T obey continuous residence. Testing whether certification is an interval for all such sequences forces intersection closure. threeLaw proves the iff for all convex three-slot inventories.

WindowTests.twoColors gives a second exact diagnostic. For the single observer, the two-label cyclic rule works whenever deletion permits, on every convex three-slot inventory and all weights, iff a least log certificate exists. localLaw lifts this to the earlier anchor-relative replacement criterion for every Boolean response, unit output observer at a legal anchor. replayLaw gives the many-observer packing equivalence when every observer has a least certificate and the supplied inventory has continuous row residence. Full response logs and known inventories are essential to this interpretation. The formulas do not establish native availability or a Vepo backup mechanism.

## Independent tests

A fresh Sol reviewer derived the interval argument and noted the integrality boundary. Two half-capacity slots could withstand losses costing less than one for a single query while holding no indivisible plan. Another Sol audited the types and supplied the one-query gap control. Costs unknown. window_control.py checks 6,400 combinations of monotone loss rules on three slots, capacities zero through three and quotas zero through four. Five of the twenty rules fail the two-label test for some weights. Direct enumeration of backup multisets, all masks, ordered pair bounds and cyclic plans agrees on 10,584 small interval instances. These are abstract controls. Next test the proof complexity of the released separate-triangle policy in Round 16 Possibility.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, pinned CLI/MCP 2bb27f6. Guarded op 3192 from 6667b2521e6afdcb191b6c0f7ba777f6af207c29fa0117eb82a51a6cc56564bf to b7fb2abf7f113e561488bf3945a7d4ab070bdf650f1d0e174550456b8790d58c. Sync and verification of 234 paths by revision, bytes and mode. Configured check selected cargo fmt only and passed with the inherited host lock advisory. No Rust tests selected. No recurring Vepo failure in usage review.

    set -eo pipefail
    for round in 5 13; do python3.13 -B ~/repos/vepo-research/Tools/exchange.py check "$round"; done
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-windows/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/window_control.py
    CHECK_CHANGED_FILES="$(vepo ls b7fb2abf7f113e561488bf3945a7d4ab070bdf650f1d0e174550456b8790d58c research/lean)" vepo check

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,036 theorems in 191 modules. 88 axiom free, others within propext, Classical.choice and Quot.sound.
