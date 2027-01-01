# Exact diagonal runs for physical Pareto sums

Private 7995315fa87895c6330ba10a5b1da86baf68340c749b245254c89bcf1ccb9c2f. bridge849 e023c34798f3e540286c63b0e85f26fe88955495149adbaa1b4bf71920d9d6fd. donors837/data.log 34b0780dd026ca03e964c4f20835053604b6b45f6cc7e3f7505f3f6ae3e2ed69. Direct and verified bash "$E/replay.sh" in Slot.

Specialize [Pareto sums](https://arxiv.org/abs/2409.10232) to a representation by closed integer intervals on x+y=s. Two intervals multiply into one on the sum diagonal, with endpoints added. Every integer x in that interval can be split by taking max(left start,x−right end) for the left child. Shifts translate x and s. For a union, process all starts and ends plus one in increasing x. Until the next event, active minimum s gives lowest y at each x. Against previous minimum b retain precisely x≥s−b+1. This suffix is strictly decreasing in y. Merge adjacent pieces on the same diagonal. As Sol notes, the source may vary across a merged interval. Keep incoming arcs and re-scan for the selected point, then reconstruct recursively. The proof stores distinct cost pairs with one witness, losing multiplicities. With M run products the sweep takes O(M log(2+M)) work and O(M) space. Sparse sums such as (2i,2n−2i) can require singleton runs everywhere.

1500 random sweeps and 303 small end-to-end cases pass. All 23 previously available fronts match with verified witnesses. On 143 base visible, 39246783 individual pair trials become 123211 run products and 1195245 retained points become 48022 retained intervals. 16 intervals at root. Counts describe discrete work units and omit DD operations and sweep overhead. No timing claim. All 12 physical fronts have one run. The remaining 143 provider visible case passes the former arithmetic bottleneck and stops on the 180k memo guard, so complete coverage prediction failed. Next try order zero and direct certificate transfer, and audit selected physical sources.

Six temporal spans in history118/history.txt b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1, indexed from Git d6036f206787580a4b0f6d8548b43e1579589ecf. earlier836/sources.json cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800.

```
119→103 3b408da2a0cb96ee80b13460ac6a8279a11885c5 1d20dd388ff75ce230120d22b345b1478a4abd2c
143→127 c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 4da1308fba64897d6e075db848fa62dd06f460cc
167→151 58192cd60acde0c2f502c39cfe0224510997f1d3 dbedef2fd9fa7968043730354a3acd76896c16ed
191→175 a1c0d3c89df136a1604b9aaeff50f61f57e8b7ff 2907b697a3795119e2053a2d9f1dee20402a4987
215→199 70b281676775c0da461cb3fb926d25bfb08cf0ba d1d842d09b8d96d259c53bb8850b6d67fad241c5
239→223 8f8d32124e6d7d8a6a0273ff47246079c9a47d06 4b027f1c37cd1d263cd5a821c3ac422d57f9f810
```

Evidence 9237af87b2a2344ea9be45ee47c69fa4222299c7a091c9722f84cbab940e3f6b.
