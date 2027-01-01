# Compiling exact visible products into physical edits

Private 7028e840fae08e286cd196477b3f4017b5a1df42a1cc1b1fed9c003ec5f8dafb. Prime714 c91cfd8392febdb972a35cda9466d6ceecadd9686e291ecb1f33718276e65fd2 identifies 52 factors on the large native712 example. A patch per local alternative suffices for all 63331869759897600 answers. It is possible to choose a single old endpoint here and all the new endpoints vary in just 113 physical coordinates. Across all 26 constructed and historical inputs each product passed verification, sometimes requiring a variable old endpoint.

## Construction

Take the first option in every factor and obtain an attaining pair. Change each nondefault alternative in one factor at a time, obtain a pair by pinning final observations, and record the old and new physical differences. Require each coordinate with any variation to belong to a single factor across both endpoints. Store the values of that coordinate as a finite table indexed by its owning factor. This is a restricted [witness synthesis](https://arxiv.org/pdf/2103.05550) problem, with a domain given by [relational factors](https://arxiv.org/abs/0705.4442).

Check a clause by intersecting the sets of local options satisfying its negated literals within each factor. The negation is possible exactly when no fixed literal refutes it and every local intersection is nonempty. Normalize each observed term by dropping full local domains and collapsing empty intersections to false. Check exact equality with the old observations, caller truth, and the target XOR in each factor. Charge mismatches on each factor's owned bits. Differences from the normalized local fees must be constant per factor and sum with the other mismatches to the diagram offset. Thus every combination, including untested ones, realizes its reported price and all constraints.

## Costs and limits

The large example takes 61 individual witness solves with 2281511 scan visits, 203880 difference tests, then 17390 hard clause literals, 2468 caller and 11538 observation checks. All 26 consumed 411 solves and 9443608 scan visits. A further twelve deterministic combined selections per case passed endpoint and price checks. An amortization issue remains for infrequent queries. The next test retains witness information inside the original search so that this setup can be avoided.

Sol warned about hidden Boolean interactions. Start with two off pairs each requiring exactly one member to turn on. Add two initially forced-off hidden bits. In the final assignment require these bits to contain a function of the first member in each pair and its complement. The fee is always three. An OR produces overlapping patch owners. An AND passes the owner test and all single changes but fails jointly. Both were rejected. These examples have a prime visible decomposition while no implementation with each coordinate depending on just one factor can realize all four outputs. Replay bash "$E/replay.sh" from the Slot with E here.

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

Evidence 39b5dad693be1792f6a7ef87ab4d00b965d8d94f89f02fed7d0f2db33f71dc5f.
