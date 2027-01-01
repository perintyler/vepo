# Verifying ancestry hints

Run `python3.13 -B research/delta-algebra/test_row_hint.py -v`. This research module has no store access and changes no planner. An untrusted worker suggests which rows to read. The caller supplies a trusted pair of distinct integer tip IDs, two positive integer multiplicities, a fetch budget and a reader of complete parent lists for a finite immutable acyclic graph. The integer order is the ID tie order. Edges have cost one. Provider exceptions propagate. Cycles in fetched proof rows are invalid.

    tips = (10, 20)
    parents = {10: (7,), 20: (7,), 7: ()}
    frame = encode(tips, {v: parents[v] for v in tips})
    answer = receive(frame, tips, (1, 3), parents.__getitem__, budget=2)
    assert answer == Answer((10, 20), 7, 7)

The result gives ordered maximal tips, the least-ID common ancestor minimizing total distance from these tips, then the corresponding minimizer from both original tips weighted by multiplicity. Fewer than two maximal tips means no planner choice. No common ancestor means no choice. An outer None instead means the caller needs a fallback. No agreement about scores, full history, unavailable objects or later queries is promised.

## Wire format

One externally delimited bytes object starts with a little-endian 16-bit integer. Bits 0 and 1 flag the initial tips to enqueue in query order. The upper 14 bits count all scheduled rows, from 1 to 16383. Pop the FIFO and read the row once. In provider order, skip already scheduled parents. For every other parent consume one payload bit, low bit first. A one schedules it and a zero permanently declines it. Repeated declined names still consume a zero. All returned edges count toward the proof. Require an empty queue at the declared count, zero padding in the last byte and no extra bytes.

Each scheduled row has exactly one corresponding set bit among the two flags and the payload. Counting these before reading catches any single changed bit including count and padding bits. Multiple changes and stale bindings can still produce valid frames. Acceptance depends entirely on current trusted rows and query. Apply a transport size limit appropriate to the caller. The read budget bounds callback count only. A rejected frame may consume the whole budget. A caller retaining fetched rows can reuse them in a fallback with the same immutable provider.

## Why the verifier works

Close every unknown row as empty. Among incomparable tips, a pending vertex reachable from just one can point to the other. If every pending vertex reachable from either is common, no first unknown edge can produce comparability without a cycle. Known comparability persists.

For each possible rival x, add a direct edge to it from every pending vertex outside its own reachable set (including x itself in that set). This remains acyclic and attains the shortest possible distances L to x simultaneously, by inspecting the first unknown edge. Include a fresh sink preceding every existing ID. For an incumbent w and source s with rival distance t, the difference between rival and incumbent distances is at least

    t − min(d(s,w), t + d(x,w))

using the known distances d. This expression is nondecreasing. The constructed graph attains the bound at t=L because any new improvement of w must pass through x. Summing with positive weights gives an exact adverse test including ties. Without an incumbent any achievable common candidate refutes absence.

For p pending vertices, store their reachability masks in order of increasing distance from each tip. A least set bit in the complement finds the nearest allowable detour. At v vertices and e arcs the proof takes O((v+e) ceil((p+1)/word_bits) + p log(p+1)) word operations with bounded weights and constant-time dictionary access. Python integer and dictionary costs may vary. Large frontiers can require quadratic space in bits. No speedup in CPU time is asserted.
