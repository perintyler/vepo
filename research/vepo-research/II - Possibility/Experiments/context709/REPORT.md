# Synthesizing a billion choices and hundreds of millions of simultaneous ties

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. On 16→0 from 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf, fast.log gives a single new B input and 30 pairs. Under independently weighted positive occurrence fees the union contains exactly 1073741824 potentially efficient visible effects. At unit price per occurrence and no prepaid files, exactly 268435456 effects tie at the optimum (28,30,30). With all 37 affected files prepaid every effect ties at (0,30,30). The unit occurrence objective differs from the original byte charges, which range from 5961 to 20239 across that family. This is a constructed static problem. No claim that the developer's workload has such ties.

## Construction and proof

Choose a Boolean model x satisfying B. A selector nominates two signed literals from one extra F clause and forces x to falsify that clause. Suppress gate and caller switches, require a visible active guard per chosen variable and use at most one selector per variable. The desired final images flip exactly one switch of each selected pair. Each final hard clause needs an unselected true literal or a pair ensuring truth for both choices. Since pairs are independent this condition is exact. As Sol observed, equal signs alone would be insufficient. Our pair literals are both false in x, so the pair or both complementary literals in the row suffice. We use this as a Boolean synthesis problem on 459 candidates. Packed unit propagation in filtered709 excludes 93 candidates impossible at the input or one endpoint.

Z3 4.15.4 was only a candidate source. Both initial queries and the 40-pair finite-domain query were unknown, while requesting 24 gave 30. The filtered version returned 35 for threshold 31 after inconclusive larger queries. See LIMIT.md and logs. Default generic queries reported 1034404 resource units at a requested 1M setting, below our 4M reporting stop. Finite-domain calls reported at most 1M. No maximality claim.

Independently check the combined cube by substitution and the cones708 conflicts by preserving fixed plus one pair's varying terms. For 30 pairs all 30 pass. A separate symbol707 solve of the full two-endpoint problem gives precisely the product of these alternatives, verified by normalized diagram identity. Every choice changes one distinct occurrence per pair with exactly one physical mismatch. The antichain characterization in weights706 excludes competitors under positive charges. Counting path unions using only path identities with remaining occurrences takes 120 transition visits. At 28,29,30 paths there are 268435456,536870912,268435456 effects respectively. Full antichain solve used 54 states, 46634 scans, 1229 created and 114 reachable diagram nodes. Donor maximum on this interval in cones708 was 18 pairs.

For the 35-pair second candidate one proof fails on 1526/1527. Only 34 independent separation certificates remain. The full symbolic solver counts 38654705664 effects over all positive priorities in 151 live nodes with minimum physical cost 34, so the 35-toggle pattern alone misses answers. This motivated a full query engine that retains alternative charges. Replay bash "$E/replay.sh" from the pinned Slot with E here. Next synthesize stronger adversarial inputs and resolve original byte fees and tied output ranks without expanding effects.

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

Evidence 61bd7c6080555b959d2e6090817a7092e39f1bbc6b83a49e0bdb9b39ec20e77b.
