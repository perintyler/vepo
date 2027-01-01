# Nearest full lift with exact caller truth

Private b67095d60acc3636380260fec820e5e5c26e77436de3854e1f4a996e1e128cfb. Take all 24 changed cases, 22 distinct interval and assignment pairs, from exactlift666. Bits include both physical source switches and gates. Given x, pin the full caller conjunction for every active caller and the disjunction of negated inputs for each inactive one. Translate full clauses and pins into flip coordinates. The objective is the number of flips. This is a partial MaxSAT instance with one soft unit per bit. The [implicit hitting-set approach](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) separates hard satisfiability and soft choices. Here propagate a support bound on the hard formula and compile exact optimal choices recursively, comparing [component caching](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf) with and without the bound.

## Proof

Start with an empty bit set. For each clause, once all negative variables are present add every positive variable. Iterate to a fixed point. Clearing all flips outside this closure preserves every satisfying assignment on the retained variables. A clause with an outside negative becomes true, every other clause is unchanged. Strict positivity makes this restriction valid for every optimum. Sol's example ¬x∨¬y with x free in cost and y costly refutes preserving all ties for zero-cost bits.

Repeat after each branch and unit propagation. Split by incidence components, adding costs and multiplying counts. Branch on a bit in a currently violated clause, choose every least-cost alternative and add their counts. The cases are disjoint. When no positive-only row remains, all remaining bits false is the unique zero-cost extension. The plan unpacks a rank by concatenation at alternatives and mixed radix at independent products. There is no need to expand all ties. The independent audit starts from unit consequences in the original coordinates. Any extension satisfying a violated clause must flip at least one still-unchanged variable in it. Explore those supersets until a solution or the cost bound and merge identical partial sets. A feasible proper subset cannot lead to an optimum strict superset.

## Results

Direct and restricted solvers agree and the independent audit reproduced every optimum mask. There were 417 optimal answers summed across inputs. Local preference cost 643 total, exact cost 634, with 7 inputs improved. At 16→0 the three values are 14, 59 and 117 with 80, 1 and 96 ties. The earlier preferred values were 15, 60, 119. Direct truth tables on 1200 six-bit formulas include 313 unsatisfiable. A control of 200 disjoint binary requirements yields 2^200 optimum masks with 202 memo states. This represents an exponential family with a linear-size plan on that input.

The forecast of components below 60 failed. The largest remaining component has 141 bits on an 8→0 query with only one initial violation. A 16→0 example starts with 18 violations and retains 83 bits across four components after closure and propagation. A simple disjoint-positive-row lower bound with unit cost is 11 there versus 14 attained. The last example has 180 violations, forces 110 flips, and retains only 17 undetermined active bits.

Across all 24, charged visits to indexing, forward propagation, simplification and component incidence total 518780 versus 5247707 for ordinary decomposition and caching. Memo states total 351 versus 1374. The filter improves these combined visit counts on 15 cases, loses on nine. The 14-flip instance dominates, 37680 versus 3014239. The 117-flip case loses 25422 versus 22353. This omits hash operations, parsing, graph setup before translation and verification. No runtime inference. The input formula and reachable set can be wide even if the optimum is tiny. These calculations optimize physical variables without pricing source edits. Next minimize visible path and labelled byte costs.

Replay bash "$E/replay.sh" from the pinned Slot with E here. Inputs exactlift666 sample.log under evidence 1bb988d221c70d31df42a561ba207b348a557ed0f78a469a413cfb2a3d298a6f.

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

Evidence efaee3489e2a1b05351668d72573ab81fbd66a3dfa2d1af6e3508527e81ab2a4.
