# Localize all ways to order a monotone route through a given state

Private b6f2ca7086ffc7ab6c937239cf7ef843320952dad92c959cb4bf3381263a0701. ideals856 79bfe98d77b908b76dc27286d8ef74090fa7e60165ae6435086ce6c5ae868a03. Direct and verified bash "$E/replay.sh". Same selected physical endpoints, no claim over alternative starting witnesses.

After fixed-coordinate closure take a directed graph of every possible lifetime witness, from each positive to each negative of each mixed clause. These arcs are alternatives. Contract SCCs for ordering purposes only. For any feasible target bit set T, split each leg of a valid monotone schedule by SCC and stably sort the pieces in a topological order, retaining every original simultaneous move within each component. No weight grows. Every clause has a positive arriving no later than some negative retires. Across distinct components this pair stays ordered by the graph or target boundary. Within one component the original comparison survives. Hence an ordered solution always exists when any solution does. Sol specifically warns against treating an SCC as a single indivisible step. See test857 for the three-bit example. Compare [monotone graph constraints](https://arxiv.org/abs/1406.0043). This step exchanges the search over witness arcs for exact independent local endpoint tests.

For the first leg in component C only check clauses having all their negatives here and at least one local positive. Ignore one whenever an external positive belongs to T. In fact external positives in such a clause are earlier, external negatives later. Clauses with split relevant witnesses hold automatically. The second leg uses the same test after complementing the bits, swapping signs and reversing time. Given T, each local search enumerates subsets of C and tests predecessor steps with total original weight within capacity. Cost O(3^c) subset transitions per component of c bits. If total weight fits, the entire selected subset fits in one move.

Oracle compares every target on 170 six-variable formulas plus the three-bit trap, including failures and direct boundary checks. In 12 real cases all large-weight components have at most 11 representatives, with at most three outside bits per leg. For 143 provider the only one weighs 11, with seven representatives and one outside bit per leg. Next compile the local membership predicates into constraints and count all routable physical targets.

Six temporal spans in history118/history.txt b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1, indexed from Git d6036f206787580a4b0f6d8548b43e1579589ecf. earlier836/sources.json cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800.

```
119→103 3b408da2a0cb96ee80b13460ac6a8279a11885c5 1d20dd388ff75ce230120d22b345b1478a4abd2c
143→127 c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 4da1308fba64897d6e075db848fa62dd06f460cc
167→151 58192cd60acde0c2f502c39cfe0224510997f1d3 dbedef2fd9fa7968043730354a3acd76896c16ed
191→175 a1c0d3c89df136a1604b9aaeff50f61f57e8b7ff 2907b697a3795119e2053a2d9f1dee20402a4987
215→199 70b281676775c0da461cb3fb926d25bfb08cf0ba d1d842d09b8d96d259c53bb8850b6d67fad241c5
239→223 8f8d32124e6d7d8a6a0273ff47246079c9a47d06 4b027f1c37cd1d263cd5a821c3ac422d57f9f810
```

Evidence 4cd66237bbd46591e1dc4e6f91d245911cae16d033df476e45e680673680040b.
