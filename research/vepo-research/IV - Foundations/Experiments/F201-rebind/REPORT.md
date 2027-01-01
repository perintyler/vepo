# Retained prefix totals determine every current label

Consider F200 with an immutable Boolean source per full (Delta,path) key, independent values over all keys, and one known expected bit per occurrence. Suppose the ordered panel and every prefix disagreement count C_i remain available. An old source at position i has value

    expected_i XOR (C_i − C_{i−1}).

Thus even positions being replaced can supply their original raw flag. If U_d distinct source paths required in the resulting panel at Delta d were absent from the old panel, exact rebinding requires and suffices to acquire Σ U_d paths in Σ ceil(U_d/64) calls to a reader that accepts up to 64 paths at one revision. If any such source is unread, flip its bit only. The new prefix ending at its earliest occurrence changes by one, with identical prior evidence and transcript. Correctness on both inputs is impossible. Sol rebind_price independently supplied this argument.

This is an elementary inversion of a triangular measurement matrix, different from choosing [sparse rectangle partitions](https://page.math.tu-berlin.de/~felsner/Paper/loc-bip.pdf) to optimize maintenance. The bound assumes no other retained evidence or cross-revision implications. Reconstructing a whole dictionary can itself involve substantial local work. The prototype wrapper performs that reconstruction outside the saved module and operates on the exact current panel only. It is not an optimization already enabled in summaries.py.

## Native regression

Use the last full panel state of F200 at cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, on the same 84 paths as e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826. In rotation mode repeat the 84 identical assignments, switch position zero to the other revision while replacing position one by an alias of position two, repeat this edit, and restore the original keys. Preserve expectations at each position. Both syntax receipts are clean.

The unwrapped module reacquired 84,2,2,2 paths over 2,2,2,1 calls. The reconstruction wrapper acquired 0,1,0,2 paths over 0,1,0,1 calls. Each run separately initialized via two calls for 84 paths. All prefixes, including the intermediate states and previously missed final no-op, matched direct accumulation and every update wrote zero summary records. No runtime saving is inferred. The new controlled regression used 13 planned and actual native calls after counting groups on a dry run.

From the Slot run python3.13 -B on probe.py by path with PYTHONPATH set to the Slot research/foundations directory. Default is the offline replay first.txt. The bounded native run used --native. New work below 100000 structural units for the three passes including plan incidences, prefix lookup and label comparisons. Inference unknown. Saved cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 35afa679f8b13294bdfa1935cb7232f513ace2f9cb94cee77fd551ff6f320fa2.

Next characterize how much evidence survives a lossy projection to selected group totals, and how adaptive reacquisition differs from a fixed read plan.
