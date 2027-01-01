# Sparse validity explains much of the local success

Private 6d74cfed30dde4ecdf15b3d91d699f23aa4adf671f083eed9bdf75cb40706164. image871 15f3a9a0abaeb6dd4c155653d999be2dcbdc4d821b2c014d337424478b167df4. Same conditioned components from transfer870. Direct and verified bash "$E/replay.sh" in Slot. Compare [symbolic reachability](https://www.cs.cmu.edu/~emc/papers/Conference%20Papers/symbolic%20model%20checking%2010%20%20states%20and%20beyond.pdf) to explicit search restricted to satisfying assignments.

For each exterior, use branching with repeated unit propagation to enumerate only valid subsets, then order by increasing weight. Keep postings of reachable predecessors by exact weight, one bitset per absent coordinate. Intersect all columns absent at the target within its predecessor weight window. Nonempty intersection identifies a reachable subset within one legal packet and conversely. Every proper subset has smaller weight, as Sol notes, so insert completed groups only. A unit tie test with two requiring simultaneous change and 100 additional random tables pass. Real and synthetic comparisons check reachable cardinality, valid cardinality and every emitted reachable member.

All 26 real local tables finish both ways. Total 21670 valid entries. Sparse charges 108430 propagation literal visits, 410134 weight and 354500 transpose positions plus 400034 word intersections at full column widths. Sorting additional. Symbolic construction charges 116710 apply and 28218 upward calls, 27396 new nodes, excluding cube extraction and membership comparisons. These different operations do not imply a timing ratio. For 127's 14-bit block only 63 states are valid per leg, versus 913 and 1021 diagram nodes allocated. Sparse is a serious alternative.

Synthetic contrast. Two hub bits, n satellites. If both hubs agree, force each satellite equal to them. Otherwise allow all. The witness arc union is strongly connected. At unit cap change either hub, any subset of satellites, the rest, then the other hub. All 2^(n+1)+2 valid states are reachable. With hub variables first, each successive bounded reach layer reduces on mixed hubs to a satellite cardinality threshold. The live root at a given layer has quadratic size at worst. At n=64 the construction actually allocates 7077 nodes total across 66 steps to represent 36893488147419103234 valid states. Sparse skipped above 100000 rows by prior rule. At n=14 both pass with 32770 states and 502 diagram nodes. Next use the symbolic predecessor relation to reconstruct globally ranked paths through the missed intervals.

Six temporal spans in history118/history.txt b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1, indexed from Git d6036f206787580a4b0f6d8548b43e1579589ecf. earlier836/sources.json cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800.

```
119→103 3b408da2a0cb96ee80b13460ac6a8279a11885c5 1d20dd388ff75ce230120d22b345b1478a4abd2c
143→127 c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 4da1308fba64897d6e075db848fa62dd06f460cc
167→151 58192cd60acde0c2f502c39cfe0224510997f1d3 dbedef2fd9fa7968043730354a3acd76896c16ed
191→175 a1c0d3c89df136a1604b9aaeff50f61f57e8b7ff 2907b697a3795119e2053a2d9f1dee20402a4987
215→199 70b281676775c0da461cb3fb926d25bfb08cf0ba d1d842d09b8d96d259c53bb8850b6d67fad241c5
239→223 8f8d32124e6d7d8a6a0273ff47246079c9a47d06 4b027f1c37cd1d263cd5a821c3ac422d57f9f810
```

Evidence 89d54a71be61859e798e4a5fada4ed179f05d15ff5b729602ae11920e8f758a1.
