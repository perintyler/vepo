# Relaxed optimality as a certificate for families of input states

Private 24b645cc09ab32cc1db2d7f92ea12f43fc9dd22593a7d0b1436d121ced44f8dc. On 16→0 query 5 the identical six-mask Pareto frontier extends to a strict superset of the region671 guard. A private occurrence cube alone certifies 2^482 attached inputs there, versus less than 2^299 in the original guard. This extension uses the seam and lexical base. Coverage within the union A from coverage673 has yet to be measured.

## Transfer by a lower bound

Relax the final hard clauses, caller equalities and billed occurrences to arbitrary subsets. Always charge all flips. Every full mask remains feasible in the relaxation and each of its prices can only decrease, including distinct paths. If every relaxed efficient mask is full feasible with the same price, the two priced mask frontiers coincide. A strict relaxed dominator may be chosen efficient by finiteness, so it transfers. Conversely a full strict dominator would be a relaxed strict dominator. Sol pointed out that retaining only a witness per vector loses control of ties. With x∨y from 00 and separate unit paths for each coordinate, the x flip transfers when x is required. The y flip then fails despite its identical relaxed price.

Starting empty, solve and add all failed hard clauses, changed caller observations and changed charged occurrences of the latest relaxed efficient masks. Each nonterminal step adds a requirement. This is [counterexample-guided abstraction refinement](https://ojs.aaai.org/index.php/ICAPS/article/download/13605/13454/17123) applied to a [multiobjective family](https://arxiv.org/abs/1802.08637), with an extra step to transfer optimality to other inputs. Freeze just the physical scopes retained at termination. Every relaxed efficient mask is supported there because unnecessary outside flips only increase cost. For each such mask require every final hard clause with toggled signs on the input. For each omitted caller or charged conjunction touched by this mask require both old and new activity false. They cannot both be true. All other omissions stay unchanged. These checks form an input CNF with the base and suffice for the lower bound certificate to transfer.

## Limits and replay

The target reached 198 frozen variables versus the predicted fewer than 100 and the previous 662. Retained 127 hard rows, 26 caller and 124 cost terms after seven solves. This is expensive compared with the 51 states of the original direct solve. Refinement spent 333 states, 162 proposals, 2495772 audit literal charges and 62850 guard charges. Of 24 cases, 15 finish and agree with direct solutions at each anchor and three other cube corners. Each earlier guard implies its replacement by the unit checks in check674. Each new private map cube has individual labelled witnesses. Tiny enumeration compared 1028 accepted inputs including 72 changed non-anchor feasible cases without mismatch.

Nine cases stopped before expanding oversized batches. The masks counter includes requested cardinality before the guard check. For query 9 on 16→0 there were 192631799808 masks just after adding the initially violated clauses. Even compact Pareto plans can have exponentially many ties. Next verify the universal conditions directly over the plan DAG.

Replay bash "$E/replay.sh" from the pinned Slot with E here. Prior coverage673 78b6e09f5c74e93076a0313b35ee743494036024446f9b72598f4c122a1c331b, region671 2f5a70e925647f8b282ebeb32229ed081f7e1669f0d36560aaacf584af0e1f28.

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

Evidence d08e784dfb71ef6e49433d956abc54c4d8d54dd85803ee6eafaa15ebfc0cd403.
