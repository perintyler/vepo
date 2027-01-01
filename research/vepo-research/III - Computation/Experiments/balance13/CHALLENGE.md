2026-12-19T09:39:51Z

# Prefix validation refunds insertion probes on all-hit inputs

Consider one initially empty index for a fixed length (L), one product mask, (m) arrivals, and (nge1) distinct keys. For a newly arriving distinct key after the first, let (d_i) be its longest common prefix with any earlier key. Its (d_i+1) probes include the differing byte, even when that byte selects a branch. Each duplicate costs (L), and the first arrival costs zero. Count a trie position as a nonempty prefix, including positions in compressed edges. The first key contributes (L) positions and each later new key contributes (L-d_i). Thus, with (U) final positions, the source probe count (P) satisfies

[
P+U-L=(n-1)(L+1)+(m-n)L.
]

With a complete anchor in the final trie and every key demanded, the shared validator performs one mask membership test at each of the (U-L) positions outside the anchor. The equation counts two separate units. A full exact trace check on every distinct key with the same anchor exemption uses ((n-1)L) mask tests, or (nL) if the anchor is also checked. Against the equal-anchor baseline, the validator saves ((n-1)L-(U-L)=sum_i d_i) mask tests. That equals the insertion probes on later distinct keys after removing their one differing-byte probe apiece. Both radix variants have already incurred the same source probe count.

If only explicitly recorded branch literals are tallied, use (B) for the number of outgoing branch positions outside the anchor. The validator then has (B) literal tests and (U-L-B) interior tests. Adding only (B) to (P) leaves exactly the interior-count residual. That residual need not be small. Two keys with disjoint first bytes have (B=1) and (L-1) interior tests outside the anchor. If interior testing requires a fresh source observation, charge it separately from mask membership. The given insertion rule does not establish source observation costs inside the validator.

## Partial demand

For a fixed demanded set (D) containing the anchor, let (U_D) be the number of positions in the union of its paths. The exact adjustment is

[
P+(U_D-L)=(n-1)(L+1)+(m-n)L-(U-U_D).
]

Consequently the aggregate remains order independent with fixed demand and final keys, but the all-hit total can overstate it by a full path per omitted key. For instance, with keys `a` followed by (L-1) copies of `x` and `b` followed by (L-1) copies of `x`, demanding only the first key costs one insertion probe and zero mask tests, for either arrival order. The deficit is (L). In general the deficit is between (n-|D|) and ((n-|D|)L) for positive (L). The lower bound counts omitted terminal positions, attained when every key shares its first (L-1) bytes, for key counts within the alphabet size. The upper bound counts each omitted path in full, attained when omitted keys have mutually distinct first letters absent from demand. If the anchor is outside (D), take the union with the anchor path before subtracting (L). This counts only tests on demanded positions outside the already known anchor.

For a warm nonempty index, write (T_0) and (T) for the sets of original and final trie positions, (F) for newly introduced keys, (q) for arrivals duplicating a key already indexed, (Csubseteq T_0) for positions still certified under the same mask, and (R) for demanded positions. The same insertion identity gives (P+|Tsetminus T_0|=|F|(L+1)+qL). With retention and one test per demanded uncertified position, the validator uses (|Rsetminus C|) tests. Adding those to (P) replaces the all-new-path term by the net correction (+|(Rcap T_0)setminus C|-|(Tsetminus T_0)setminus R|). Demand shrinkage and cache misses can therefore have opposite effects. For an empty warm starting index with a first arrival, use the cold identity.

## Strong baseline and scope

Full digest authentication charges (L) digest byte updates per fully authenticated length-(L) buffer. Exact comparisons are additional. Each accepted exact hit compares (L) bytes under the stated bytewise model, and each rejected candidate incurs its actual comparison prefix and first mismatch. Fresh scans charge (L) mask tests per remaining distinct candidate scanned in full. A retained anchor can reduce the mask-test count when the same certification is available to this baseline. The number of full authentications, comparisons and fresh scans depends on the baseline's hit, retention and demand rules. Digest byte updates, comparison probes and mask tests remain separate counts, even if an implementation can share a source read. In particular, the radix identity alone does not rank the strong baseline and the shared validator in time or memory.

The identities cover equal-length keys and one successful product predicate with stable certificates during a pass. For disjoint input groups or masks with distinct certificates, count each applicable index and validator scope using its own probe or test events. Routing charged separately from comparison, repeated testing after eviction, and work on rejected predicate alternatives are outside the identities unless their actual events are added to the ledger. Unknown costs include source observations beyond the stated radix probes, branch representation and routing overhead, cache retention and eviction, digest construction, allocation, and relative execution costs. This is a paper derivation with zero enumerated cases and zero timing measurements.
