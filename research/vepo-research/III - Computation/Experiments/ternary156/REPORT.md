# One extra position at any ternary depth

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Inspired by the [instance complexity benchmark of Grossman, Komargodski and Naor](https://doi.org/10.4230/LIPIcs.ITCS.2020.56). Here we bound additive excess over a labeled witness certificate with multi-valued early exits and implicit evidence from mandatory namespace checks. No novelty inference from search.

## Sharp deterministic excess

As in many155 require one or more edited words per row, distinct private terminals, global original object needed even on edits, independent choice statuses by layer and every word available. Demand every singleton report with witnessed payloads on a stationary store. Opaque row overrides may occur independently. Every live query certifies all choices in that row's edited words. Every direct failure reports the first missing choice. Given all preceding passes it is possible to reach every choice. Every row must be probed, and each realized distinct stop requires a witness.

Until first reaching the original, use fresh rows while available, then repeat a live row as needed. Pick one still unknown choice per layer conditional on the queried row passing validation. Fill resolved layers with certified passes conditional on the same event. Row overrides supply their own answers. Every direct failure is new. If original absent continue packing this way through all remaining rows and until all choices resolved. If present finish private edits on every live row (preemption substitutes on untouched rows), then use packed queries to finish unresolved choices, then witness a reachable common word if needed.

At most two complete packed traversals can carry unknown choices. Each removes at least one unknown from every unresolved layer, since a live row certifies one of at most three. With absent original and no repeated rows the schedule is optimal. With repeats, a complete traversal carrying no unknowns can only be needed if no previous traversal reached original. Otherwise it would suffice to finish untouched rows and repeats would never arise. Thus besides distinct direct failures there are at most two traversals for one mandatory absence witness. With present original all private queries are charged to required payloads, and there are at most two unedited completions for one mandatory common witness, including any final common query used only when none was obtained. Thus at most one extra position. Sol independently proved the upper bound in CHALLENGE.md. For necessity use the three singleton edits of many155. An edited first choice can lose when only that row lives and the other choices need classification with original missing. An unedited first choice can lose when its editor also lives and the third row alone is disabled with all gates healthy. Both require five against four. Sharp even allowing deeper layers. Lean candidate is the decreasing maximum count of unclassified choices over packed completions and the final case split.

## Native exhaustive one-layer test

Three rows editing one distinct choice each. All 128 masks of three base commits, three directories and one original plus a restoration control. audit.py independently minimizes over position subsets covering every row, every required live payload and every live gate (including conditional edit evidence). A passing choice outside live edits needs a traversal since changing it can change a singleton without affecting any other evidence. Namespace errors here can reveal missing gates but direct stop witnesses remain required. Both fixtures had minimum total 497. All three methods agreed with 1935 native destinations in each fixture and one rotating fresh process per mask.

| method | positions | calls | sent | received | planning passes |
|---|---:|---:|---:|---:|---:|
| singleton vectors |1161|387|91332|339833|0|
| separate edit first |585|585|59670|205499|210|
| joint edit first |521|521|53142|182569|154|
| first speculative |504|504|51408|176249|442|
| revised speculative |498|498|50796|174029|466|

Four warm parses in every case. More requests and more planning than native vectors. No timing gain inferred. First client switched to an edited probe if it exhausted fresh rows before reaching the original. At two levels a single live row can encounter a first-layer failure, then waste an edited absence probe while two passing second-layer choices remain, exceeding excess one if the remaining first-layer choice passes. The revised client continues packing. Changed 36 schedules, saving six probes overall. Revised beats joint on 24, ties 104, loses on one (mask 4, third base missing, five vs four). No excess when original absent. All 127 withdrawals restored per run.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload2.json" with bind61 helper L. For payload1 use a private adjacent copy with client_first.py as client.py and fresh root, preserving parent imports. Run audit.py payload1.json payload2.json. Pins and base identities in test logs and payloads. Each run used 152 launches including controls, respectively 2384 and 2378 requests, 5786 and 5780 positions. Next decide whether the same argument scaling with arity is sharp.
Evidence manifest SHA-256 63a0cfff4263b4723e715cc55a2f0b39c99852797a1603d18b7e36a1c77c1229.
