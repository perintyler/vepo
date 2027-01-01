# Navigating a minimum trace dictionary

A query consists of a source mask and a root spelling. The router returns a dictionary address and the whole-file mask at that address. Starting at that spelling on either mask gives the same lookup trace under [the spelling observer](DICTIONARIES.md). Equal traces may route to different addresses. A cache keyed by spelling and address can miss reuse. There is no implication about Rust semantics, buildability or runtime.

For example, from the repository root with the dependencies in REUSE.md and assertions enabled, try these commands individually. Each invocation builds the index for the selected data. Reuse a Router in Python for repeated queries.

    script=research/possibility/route_dictionary.py
    python3.13 -B "$script" 021 --paths
    python3.13 -B "$script" 021 --source 0x5 --root main
    python3.13 -B "$script" 021 --source 0x37ebafa8e7a6033597001d4f718c2ba823a35b
    python3.13 -B "$script" 021 --address 0
    python3.13 -B "$script" 021 --member 0x0
    set -o pipefail
    python3.13 -B "$script" --verify-all | diff - research/possibility/routing_counts.json

File number i uses bit i−1, with one selecting the newer endpoint. Addresses start at zero. Omit the root to see how many roots use each address. The inverse rejects masks outside the dictionary.

## Index

For each main trace set all its unread bits to zero. By replay the resulting label has the same trace. Conversely an assignment is a label exactly when every set bit is read. Intersect these implications as Boolean diagrams. Count satisfying suffixes below each node, multiplying by two for each skipped level. Rank a label in file order by adding the size of the zero branch whenever the next digit is one. To decode, take the zero branch if its count exceeds the remaining address, otherwise subtract that count and take the one branch. Both operations take one step per file bit after preprocessing, with integer costs depending on the counts.

Complete each label using the verified filling rules. In 021 append the extra rows in order of zero-filled equality cell labels, then by bit 104. Set 133 to one and choose 121 for the missing parity. The label counts are checked against the separate trace and cell counts. Inversion tests the primary candidate and, if needed, the extra candidate by decoding.

## Routing

During coverage verification keep the elimination steps for each root and control assignment requiring a correction. Record each pivot's equation as a combination of the original equations. For a query, apply any certified normalization, compute the bits where the filling disagrees with the query and back-substitute. Toggle the resulting spare digits and rank the adjusted primary label. The rank proof in DICTIONARIES.md ensures this preserves the requested answers. A direct route ranks the unadjusted primary label.

For an exceptional plan inspect the three actual exception indicators. Solve a proper subset using digits 10 and 62. For a full triple of feasible parity, solving for 104 and 133 suffices. Otherwise flip a primary-only base digit and retry once, or use the extra address if the base read sets are equal. The flip preserves the requested trace and leaves the exceptional cube or changes parity.

## Worst number of addresses for one source across all roots

|Pair|Exact maximum for this router|
|---|---:|
|021|13|
|402|7|
|513|10|
|604|12|
|615|10|

Fix controls and the value of digit 79 when relevant. Each distinct ordinary schedule now returns one correction mask for the common query. A direct route contributes mask zero. Enumerate the table of each schedule on its own needed disagreement bits, at most nine here. For normalization the disagreement vector changes by the flipped bit and its column in the filling matrix. The two conditional offsets stay fixed under this flip, checked via the support of the read predicate for digit 60 and the explicit test on digits 15 and 84.

Distinct primary addresses require distinct masks, even if different masks sometimes project to the same address. Choosing one schedule for each distinct primary address gives a matching between schedules and their possible masks. Add one per exceptional root as an upper bound. When maximum matching is too loose, split on a shared disagreement bit and verify both restrictions. Each actual query survives in one branch. This search can be exponential. Even two schedules returning the same binary choice can admit a matching of size two while always agreeing.

Finally the verifier routes all roots for each witness in routing_witnesses.json, checks the distinct count and inverts each used entry. A separate worklist on the witness's enabled edges determines every required bit and checks agreement. This proves attainment for this particular routing rule. The minimum dictionary size and the optimum number of addresses per source are different objectives.
