# All nine selected cuts admit minimum-length schedules at optimal peak

Private 6d74cfed30dde4ecdf15b3d91d699f23aa4adf671f083eed9bdf75cb40706164. branch877 39d70eb8b871c17bbdce364751a04555b5ce10565be3e9dad716101810e9bd79. Same nine transfer870 inputs, direct and verified bash "$E/replay.sh". Minimum length here means the number of nonempty batches through that specific balanced physical assignment, after minimizing total flips and peak.

Given a monotone feasible leg and each original clause lacking permanent support, choose its earliest arriving true literal and last retiring true literal. The former arrives no later than the latter retires, with simultaneous transitions permitted. Keep that weak precedence edge and collapse cycles. A list schedule obeying these edges maintains at least one supporting literal at every boundary. Admit newly enabled jobs in the current batch, largest fitting first. Compare [weak precedence scheduling](https://www.sciencedirect.com/science/article/pii/S0305054807002213) and [bin packing](https://www.sciencedirect.com/science/article/pii/0166218X9090094S). Each leg needs at least its number of flips divided by peak rounded up. No claimed general approximation or universal optimality.

Sol gives a four-variable extraction trap tested here. At cap two, a=b, (!a or b or c), (!d or !b or a), all flipping up, the witness c,ab,d forces c before or simultaneous with ab before or simultaneous with d, requiring three batches. Original ab,cd needs two. Additional 243 free five-job size vectors at cap three compare largest-first to exhaustive packing.

All nine actual schedules match the sum of the two capacity bounds. Adjacent coalescing misses eight. Height-first and descendant-count priorities also succeed. All proposals checked in original clauses. In 143→103 the length drops from 328 to 99, versus 103 for coalescing. Projected bytes 329308321 down to 105251980, distinct layout bytes 21773300 down to 11066013. Peak path changes rise from two to five. Physical and file objectives can differ. Next check recovered source and provider traces against these new schedules.

Six temporal spans in history118/history.txt b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1, indexed from Git d6036f206787580a4b0f6d8548b43e1579589ecf. earlier836/sources.json cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800.

```
119→103 3b408da2a0cb96ee80b13460ac6a8279a11885c5 1d20dd388ff75ce230120d22b345b1478a4abd2c
143→127 c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 4da1308fba64897d6e075db848fa62dd06f460cc
167→151 58192cd60acde0c2f502c39cfe0224510997f1d3 dbedef2fd9fa7968043730354a3acd76896c16ed
191→175 a1c0d3c89df136a1604b9aaeff50f61f57e8b7ff 2907b697a3795119e2053a2d9f1dee20402a4987
215→199 70b281676775c0da461cb3fb926d25bfb08cf0ba d1d842d09b8d96d259c53bb8850b6d67fad241c5
239→223 8f8d32124e6d7d8a6a0273ff47246079c9a47d06 4b027f1c37cd1d263cd5a821c3ac422d57f9f810
```

Evidence 2e2a7288c9ec536ead7c2c93e3e16c887afcc109d4e8e7c6323a75192e93f514.
