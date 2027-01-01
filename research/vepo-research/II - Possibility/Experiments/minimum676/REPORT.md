# Classifying all 2^1699 choices of variables for a uniform Pareto proof

Private 24b645cc09ab32cc1db2d7f92ea12f43fc9dd22593a7d0b1436d121ced44f8dc. Fix 16→0 query 5. For a subset of the physical coordinates, retain exactly the hard clauses, caller equalities and billed occurrences whose syntactic scopes are wholly contained. Always charge every physical flip. Ask whether the resulting Pareto frontier agrees with the full one on every efficient mask including ties and every price. This is a restricted certificate class, distinct from asking for the fewest predicates in any representation.

Exactly **735 × 2^1611** subsets succeed. Of 1699 coordinates, 77 are mandatory. Eleven additional coordinates have 735 allowed patterns, with counts 30,111,196,204,131,51,11,1 at weights 4 through 11. All others are free. The 36 minimal subsets consist of the mandatory part plus one from {952,990}, one from {1473,1474,1475}, and either 2119 plus one from {2116,2143,2145,2146,2151}, or all three of {2116,2145,2146}. Thus the minimum is 81 with 30 ties. The earlier learned scope had 198 coordinates.

## Argument

The union of the six mask supports and scopes of charged occurrences changed by them is mandatory. A flip outside the retained scope cannot be efficient because removing it strictly improves flip count without affecting anything retained. A missing changed charge strictly reduces the corresponding byte price. These seeds ensure all full reference masks remain feasible at their exact prices. Success is monotone. In an exact relaxation every feasible nonreference mask is strictly dominated by some reference. Adding requirements only removes masks or raises prices of nonreferences, preserving strict domination, with reference prices unchanged. Thus a failed singleton deletion from the whole universe proves necessity. Deletions outside any known sufficient scope are unnecessary to test.

Given a spurious efficient mask in a candidate relaxation, require at least one entire currently omitted scope making this mask violate a hard clause or caller equality, or billing a change. Any successful candidate avoiding all such scopes would admit the mask at weakly lower price. A reference strictly dominating it there would also strictly dominate it in the current relaxation. This contradicts efficiency. Sol also checked the version projecting the mask down to the new scope. A dropped flip strictly improves price and gives the same contradiction. These obligations are necessary even when a billed change alone would be insufficient.

Minimize cardinality by branching on the alternative scope additions of an unsatisfied obligation, merging duplicate states. Test by a fresh Pareto solve. A disagreement produces a nonreference efficient mask because a missing reference can only be strictly dominated by a nonreference. Within one price group at most the number of reference ties plus one need be inspected to find a spurious mask when its size exceeds the reference count. To classify every subset, form minimal unions choosing one scope per obligation, absorbing supersets after each product. Check every remaining minimum under inclusion, adding further necessary obligations from failures. Each cut excludes the current failed candidate. At termination these necessary obligations suffice by monotonicity. This combines [implicit hitting sets](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) with conjunctions inside the alternatives and [minimal transversal reasoning](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf). Worst-case antichains and decision costs are exponential.

## Evidence

Starting from 28 obvious coordinates alone, main stopped at the 40M test charge after a lower bound of 79. Greedy deletion from the sufficient 198 used 170 calls and 7208 residual states, finding 81 without proving optimality. Taking that solution as the source of singleton tests, 54 calls including one positive anchor test establish the 77 mandatory coordinates. Ten further calls and 16 obligations give an optimum. The complete classification uses 118 calls including the singleton tests, 4493 states, 2452701 propagation scan charges, 1217074 cut charges, 19 obligations and 5412 union product charges. Reference construction is additional. The replay executes the optimum phase separately as well. The small oracle checked all 6368 scope decisions across 199 feasible cases by direct enumeration of all outputs, including 371 successful proper subsets on changed instances. Enumeration of the 2048 residual patterns checks the reported counts.

Replay bash "$E/replay.sh" in the pinned Slot with E here. Preserve main.err as the original probe failure. Prior broadcast675 99ea4ffb5705d5a31f7511f6d90112961dd93e9948fbb92909c3db94f39e467c, refine674 d08e784dfb71ef6e49433d956abc54c4d8d54dd85803ee6eafaa15ebfc0cd403. Next compile the union of all corresponding policy guards and measure coverage inside A.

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

Evidence 722ad1b0c80d37a4f54354fb1666a520184294dc4e95520f75e647adca90b90c.
