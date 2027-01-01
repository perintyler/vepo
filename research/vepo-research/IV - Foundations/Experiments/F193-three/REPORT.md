# Exact three-row alphabet and a faster two-row verifier

For t arbitrary independent ab OR cd rows, the worker reads one position in each row in order, choosing each address from prior answers. The verifier probes privately with arbitrary feedback and a cap of 3t, and must certify all rows even when the worker's message is fabricated, or reject. Every honest message must succeed. In this model the minimum number of messages for t=1,2,3 is respectively **2,2,3**. For t≥3 one bit cannot suffice in this ordered model. For two rows the one-bit scheme can run in three verifier batches. This improves the six-wave upper bound of F192. The application to [action-dependent observations](https://arxiv.org/abs/0904.2311) concerns exact logical query counts rather than an average distortion model.

## Why these finite searches decide the claim

A specific worker leaf gives one fixed literal in each row. Although the verifier can exploit the promise to choose its actions, its certificate must force the answer on the full input domain. Each row costs three in the worst case with its literal fixed. Put the worker's pair in a mixed state respecting the fixed bit, and answer one then zero at the two distinct queries in the other pair. Conversely use the known bit to try a zero and evaluate the other pair if necessary. The restricted costs add by independent adversarial replies.

Two extensions of any worker prefix of length t−1 must therefore get different messages, since otherwise all four bits on the last row can be forced in addition to 3(t−1). For a binary alphabet each message corresponds to exactly one last literal per prefix. Sol three_lower supplied a further necessary condition. Fix one message. Two leaves in that class cannot have the same sequence of pairs selected by the worker. Use the hard replies just described. Each verifier first touch of a worker pair must uncover a zero, so the entire verifier history is identical on the two paths. But at the first worker divergence the worker read the same bit and got different answers, so the mixed pair cannot have the same zero position. For t=3 the two subsequent pair choices must therefore distinguish all four prefixes.

For the full t=3 calculation normalize the first query to position zero, the next query after a zero to zero, and its alternative to one of the three orbits (same, mate, other pair). The four last addresses up to pair and within-pair permutations have 36 representatives. Normalize the assignment of the first prefix to message zero and try all eight remaining sign patterns. Of 864 cases, 375 permit all last literals simultaneously under that message. Fix that last row accordingly. Both earlier rows are now arbitrary and can require eight, while every last-row certificate costs at least two. Each remaining case failed the exact game for message zero.

For that game retain all consistent worker leaves. Query a free position and require success for every answer keeping at least one leaf. Stop only at globally forced results. Common residual restrictions on a row allow separating out its exact cost by additivity. Conditional branches remain a product with respect to such a row. Normalize other rows under permutations preserving the formula and erase already observed restrictions. Prune a choice whenever one surviving leaf already exceeds residual budget. This gives necessary and sufficient recursion by induction on unqueried positions. Importantly a settled row that still carries information about other promises remains available. The first solver hit its guard and had dropped such rows prematurely. Only the corrected recursion is used.

For the upper bound take zero-indexed positions in each row. Read position 0, then 0 or 2 according to the answer, then 0,2,2,0 for prefixes 00,01,10,11. Number response triples as binary integers, first answer most significant. Partition them by masks 21,104,130 (bit i indicates triple i). All three classes separately admit nine-read verification by the exact recursion. On an empty surviving class reject. Finally for larger ordered t, fix earlier worker answers, leaving a tree of depth three. Simulate hard answers to any earlier-row probes, which expend at least 3(t−3) on successful paths. Reject before the tenth last-three-row probe. This preserves honest success and soundness and would contradict the three-row bound for binary guidance.

## Three waves for two rows

Write the rows as ab OR cd and ef OR gh. Read a then send e when a=0 and the complement of g when a=1.

Write m for the message. Read h if m=0 or f if m=1. Let v be this answer.

* If v differs from m, read a. Then read c,d,g and either e if a=0 or b otherwise.
* If v=m, read b,e. When e=m, read c,d and also a if b=1. Otherwise read f for m=0 or g for m=1, together with c,d if b=0 or a if b=1.

Return only globally forced results. Both message classes have feasible three-wave plans by waves.py. The actions are exactly schedule.txt and opposite.txt. No two-wave protocol exists in the one-position-per-row model since the pair-pattern obstruction requires the second queries to switch pairs, leaving just the two sign assignments up to message exchange, both covered by the search.

## Evidence

Run python3.13 -B residual.py, triple.py, more.py, waves.py, schedule.py and opposite.py. The bounded failed run solve.py is recorded in first.txt. Counts 1250000 failed plus 60313,25400,5305,23171,3993,2981 states in successful runs. Inference unknown. Saved 360638ba90aab7c572d4044741de60c7a18cdbf092f04f69835c5a90d1ba8c81, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 94d96fd561e4d805a9c8361e3ef5a2b043a9d7c74c2a622d1320ab33e07a5444. Additional DEADLINE.sha256 digest 59078ba77aeb03010608ea53452ae075edd85fd39ed18f11cd3abd1a9d299f85.

Next implement the three-wave pair schedule and compare acquisition, logical and physical requests with the earlier 44-row code.
