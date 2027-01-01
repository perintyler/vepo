# The price of one spare error

Saved 4a266aec0fa7c56cdc20fdff2ed739153f62ca624b816702e48a7c70f8e648c4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0e0b70eb69623b54cb1fa90d3ee08d729bf2b197127f85c0fd9bd75d59fdc796.

Under F650 let m=n−1, h be the maximum length of a chain of compatible rank-valid interior reports, and d=m−h. Every such chain extends to a permutation and d is the minimum error count. A trusted investigation reads an entire interior set at one rank, at unit work. Demand exact recovery. A bound f<d is impossible.

If f>d both optimal adaptive worst-case and simultaneous work equal m. Consider a closest completion. At every rank i transposing additions i and i+1 changes exactly row i and stays feasible. Even with the closest completion itself as the true input every row must be read. Thus a perfectly consistent transcript and just one allowed fault can force m reads to distinguish only m+1 histories.

If f=d let B be the intersection of all maximum chains. Read its complement, of size p. This simultaneous solution is forced. For each i outside B take a maximum chain excluding i and any completion. It misses i and the same transposition preserves its chain. Even adaptive work must include every mismatch of the actual completion. Thus d ≤ adaptive ≤ p ≤ 2d. To see the last inequality, put each vertex lying on some longest chain into its layer by longest prefix length. Every longest chain visits each layer once. Singleton layers form B. Each nonsingleton layer consumes at least one of the d ranks left outside a chosen chain, so there are at most d such layers. The panel has d plus their count. This also follows from [Hajnal's clique lemma in Lemma 6](https://arxiv.org/pdf/0911.1741) on the comparability graph after removing invalid reports. Sol supplied a separate graph exchange proof. The application identifies the union bound with exact audit cost by a local indistinguishability witness.

For n=2k+1, report first i elements at odd i and last i at even i. Cross-parity pairs are incompatible. With f=k a history matches exactly one entire parity and has k free binary choices in its two-step gaps. All 2k ranks are needed simultaneously. Read one. Matching reveals its parity is correct, and missing selects the other parity. Finish in a second wave with the remaining mismatches. A first read can match, forcing worst-case k+1, as Sol also found. Ratio approaches two.

Python3.13.12 -B offline.py, 958512 inclusive units. Exhaustive tight-budget decision trees and panels on all 108 rank-correct streams up through four additions plus alternating n=5,7 gave the stated bounds. With slack the script checks single-rank witnesses. No physical independence, actual stale data or variable query costs inferred.

Next determine if payloads of unavoidable reads can identify which longest chain is right for free.
