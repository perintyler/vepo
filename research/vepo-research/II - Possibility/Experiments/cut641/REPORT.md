# Can a small decision tree rescue weighted counting?

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. One of four previously refused cases now yields a complete exact histogram. Under uniform old switch models of 16→8 original, 58.9559499854% require at least one syntax repair. The repair638 minimax rule changes one extra bit in fraction 1.41192096047 × 10^−19 of those, positive despite its small mass. Total old assignment count has log2 843.347648. See fixstat.log for exact integers, topo.log for all 12 occupied bins. Old models include hidden assignments. This says nothing about a uniform observation distribution.

## Algorithm

Compare [tree-guided model counting](https://arxiv.org/abs/2308.15819) and [project-join trees](https://arxiv.org/abs/2008.08748). Here the graph includes signed auxiliaries per mass640 and one whole observer. Unit-prune redundant clauses in batches. At each split on an original bit, propagate units, restrict the observer, remove fixed coordinates only and preserve all other variables even if no longer mentioned. In each residual rebuild the signed encoding, giving a unique net weight per original assignment after summation. The children are disjoint. Sol's four-bit disjunction challenge and variants with five and seven bits have the expected exact bins with and without splitting. No cancellation across different original assignments is required.

For fixed prefixes the 16→8 original min-fill width drops from 38 to at most 24 among the 14 branches surviving five selected bits. The grounded counterpart still reaches 41. Frequency splits down to width 21 on the unrestricted order fail all four hard cases under the 150k live cap. Unrestricted estimates ignore forced late observer tests. In topo641 first drop globally entailed new guards by unit refutation. For these ones their repair step already was empty. Reserve observer support as a last clique. At each earlier elimination bag over size max(12,width−10), add a power of two favoring larger bags to every original member. Choose a switch in the residual CNF by (1+incidence) times (1+accumulated weight). Recurse until estimated earlier width ≤17. Each successful leaf uses min-fill followed by the observer bits, as in mass640. The old graph and signed graph can have very different widths.

Six solved controls agree in both implementations. 16→8 original took 23 splits, 24 leaves, 1188510 generated nodes, 102009 peak nonterminals, 2454063 Apply visits and 6351 suffix states. This meets the prospective target. The other three refused on the attempt to allocate cumulative node 2000001. No use of their partial bins. Repeated elimination across branches still costs work, and these adaptive choices need further validation. Next target the regret event directly and bound the conditional fraction using a tractable subset of the denominator.

## Replay

From pinned Slot set E here and run bash "$E/replay.sh". Profile, main and topology matched on replay. The initial check script stat641 incorrectly treated each binary pair as having only one nonfailure value. Preserve its assertion failure. For three free pairs, bin k with k failures must be the zeroth bin times choose(3,k) divided by 3^k. Corrected fixstat641 verifies this relation in all three core cases and replays identically. PRECHECK.sha256 and precheck.sh preserve the earlier manifest and harness under renamed paths. No change to histogram or fractions.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f and seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, nearest639 and mass640. Git pairs and file counts, 16→0 joins last two.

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

Evidence e6710184eac77ec24854c25252a526809eb649c5dbee0f85e0e9ad668245095f.
