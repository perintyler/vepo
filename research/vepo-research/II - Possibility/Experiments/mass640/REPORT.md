# Weigh the full repair relation by old assignment mass

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. Uniform over satisfying assignments of windows635 variables V, including auxiliary gates and unreached source switches where present. A full assignment counts exactly once even if it has multiple nearest targets. This distribution differs from uniform caller vectors or distinct source images.

## Partial answer

Pair and layer | Require repair | Multiple closest solutions
---|---:|---:
32→24 both | 37.5% | 25%
24→16 both | 25% | 25%
8→0 original | 48.89908982% | 3.73469861%
8→0 grounded | 48.95833312% | 3.64583366%

All these repairs cost one. The other four formulas at 16→8 and 16→0 exceed the live node budget. The specific prediction on regret is unresolved. The two successful 8→0 assignment totals are approximately 5.6450×10^156 and 1.4228×10^151 with full integers in signed.log. Counts measure modeling freedom, without comparison to an end-to-end speed ratio.

## Construction

Compose all nearest639 roots as a multiset of pairs of distance and live Boolean cofactor. Drop false outputs, keep repeated pairs. Also propagate the repair638 program in order, computing a change predicate per updated variable by comparing its final value with the original bit. Classify each terminal by common distance, number of active optima and excess changed bits of the minimax program over the minimum. Hash-cons equal decisions. Some invalid outside-theory assignments have no answer. The 16→0 grounded query has 401 nodes including 23 terminals.

Run [bucket elimination](https://ics.uci.edu/~csp/R48a.pdf) with integer multiplicative edge labels. A live factor gives a weighted number of extensions over eliminated bits. A skipped eliminated variable doubles that number. For joint counts reserve query support to the end, and cofactor the residual factor tuple and query jointly. Strip incoming multipliers, memoize by remaining IDs including duplicates and query position, multiply back including free dimensions. Sum histograms over disjoint bit choices. The resulting counts already account for ties through the query. Counting predicate masses independently and adding them would overcount as Sol's 2-to-1 hidden multiplicity fixture shows.

Unrestricted min-fill elimination and residual product on original clauses fail six large cases. So do separate [component caching](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf) with propagation and an adaptive product after partial elimination. State cell guards prevented many residual products reaching completion. For the signed variant, first remove unit-proved redundant clauses using batches and pivot each long clause c to a fresh Boolean s with pairs (NOT s OR NOT t) for each t in c. Give s=true weight −1 and s=false weight 1. Summing over s yields 1 minus the indicator that all literals are false. Distinct auxiliaries yield exactly the original indicator by distributivity. This uses [negative weights in model counting](https://starai.cs.ucla.edu/papers/MeertStarAI16.pdf) and alters the graph, without requiring auxiliary assignments to have a probability interpretation. It should not be applied to a maximum or a feasibility projection by dropping signs.

On 8→0 original, min-fill width 43 on the initial graph becomes 17 after pruning and signed encoding, grounded 43 becomes 23. These are achieved widths on different graphs. Signed joint peak nonterminal counts 42994 and 86783. The separate decreasing-incidence decision order tested in order.log agrees on all six answers, still refuses the same four. The kept counter in product and signed runs includes both retained clauses and collection charges when present. This comparison does not isolate pruning from the auxiliary encoding.

400 random eight-variable CNFs with arbitrary small query trees match exhaustive weighted bins across ordinary elimination, signed elimination, raw component caching and product. The four smallest historical cases agree by all approaches. All six completed signed histograms have totals equal to separate signed counts without a query. Remaining large cases motivate conditioning before elimination, with signed auxiliary cancellation inside each partition.

## Replay

From the pinned Slot set E here and run bash "$E/replay.sh". Verified byte-identical replay. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f and seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, with repair638 and nearest639. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Evidence 098cb150d851ca48d3dd9cdbbe7ff74be3a1b4c257a2be7eecebe9f3cff5ec32.
