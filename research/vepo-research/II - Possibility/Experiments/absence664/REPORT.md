# When the caller may demand absence

Private b67095d60acc3636380260fec820e5e5c26e77436de3854e1f4a996e1e128cfb. Keep lexical and seam constraints, vary all additional grounding clauses. Preserve the exact set of feasible caller truth vectors. This is equivalent to preserving every partial signed request, since a complete vector is a special request and partial ones are existential projections. Relative to lawindex663, introduce a bit equivalent to each distinct caller conjunction and allow both the bit and its negation as independent positive requests. Inconsistent requests automatically fail. This reduces [projected equivalence](https://www.aiinternational.org/Papers/JAIR/Vol18/JAIR-1811.pdf) to the prior positive-language compiler. Sol's example observing p with options x and ¬x∨p shows why independent witnesses per clause cannot characterize joint sufficiency.

| Interval | Optional | Positive minimum | Exact minimum | Exact ties | Essential | Number of sufficient selections |
|---|---:|---:|---:|---:|---:|---:|
| 96→80 | 111 | 22 | 26 | 4 | 34 | 1785 × 2^77 |
| 80→64 | 247 | 5 | 21 | 2 | 34 | 59202 × 2^213 |
| 64→48 | 25 | 0 | 0 | 1 | 0 | 2^25 |
| 48→32 | 33 | 2 | 3 | 1 | 3 | 2^30 |
| 32→24 | 13 | 0 | 0 | 1 | 0 | 2^13 |
| 24→16 | 53 | 2 | 8 | 4 | 10 | 9 × 2^43 |

The positive cuts all remain minimal here, a finite observation. Physical witnesses confirm each of the 72 minimal cuts. The full contradictions use unit propagation plus one binary split on one request. 2572 exhaustive small selections match the oracle of exact observable vectors. Source parsing excluded. For 80→64 the signed comparison alone takes 10938968 charges. Direct signed selectors hit the 40M forward guard at 16→8, 8→0 and 16→0. All three remain unknown for exact selections.

## Diagnostics on large cases

Resolving hidden bits while retaining explicit observable truths hits the same guard. A positive selector version dropping intermediate contexts already refuted under the base before folding gets through 8→0 projection. Every dropped clause contains a selector conjunction incompatible with the base, so correctness holds on base-feasible requests.

Another representation collapses physical and observable bits whose two implication signatures coincide under packed unit assumptions from the base. Agreement includes both diagonal assumptions, proving equivalence, with the sign-reversed version proving negated equivalence. A refuted assumption fixes its bit. Then two renamed copies sharing visible variables test whether a hidden bit could take opposite values. Contradiction means a function of the visible coordinates under the base, so retaining the bit preserves the equivalence test. This uses the principle of [independent support discovery](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) in reverse. It need only find some functions. All restrictions by optional laws inherit them.

The resulting projected full clauses that survive unit filtering by the base number 6272 at 16→8 and 4209 at 8→0. Each specifies a request to forbid by negating it. 16→0 still trips the forward cap after retaining 17 extra functional variables. These are intermediate diagnostics. Next reduce those requests by implication under the fixed base and exploit prior proved positive constraints. Replay bash "$E/replay.sh" from the pinned Slot with E here.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence eacd39ab9de6f6a006251f9621d3bee436ec7a9ace85db26e58fd73918d39992.
