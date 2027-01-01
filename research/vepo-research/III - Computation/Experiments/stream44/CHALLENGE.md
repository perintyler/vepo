# Paper challenge for stream44

Let K = min(b,T), with b ≥ 2, T = 2^d ≥ 2, and 0 < δ ≤ 1/4. Logs are base two. For a final decision with public coins, the worst-case state lower bound is

[
Omegaleft(Kleft[1+min{log(T/K),log(b/delta)}
                     +logmin{d,1/delta}ight]ight).
]

The bound allows two-sided pointwise error. The public-coin upper bound below matches it when computation is unrestricted and shared randomness can be revisited. Padding with duplicate receipts allows exact stream length. For T = 1 every stream is legal. Take 1/δ as infinity in the deterministic bound.

## Sparse occupancy

Partition the cube into T/2 disjoint edges of one fixed direction. For each edge label, fix a singleton endpoint. Alice inserts singletons from distinct labels and Bob queries a set of labels by inserting their edges. Alice's receipts are mutually disjoint, Bob's are mutually disjoint or identical, and a cross-conflict occurs exactly at a common label. The state sent once after Alice is a one-way message, with the stream position fixed.

Use k = min(floor(b/2), floor(T/4)) groups, with L labels per group, one uniformly chosen label per group. For T ≥ 4, k is of order K. Choose L a power of two at most min(floor(T/(2k)), 2(b-k)). Bob can query each bit of one selected label by inserting the L/2 edges in its group with that bit set. Random-access decoding gives at least k log L times (1 − h₂(δ)) bits, by conditional entropy of the independent bits given the message and shared coins. This gives Ω(K[1 + min(log(T/K),log b)]).

With L a power of two at most min(floor(T/(2k)), max(2,floor(1/(4δ)))), decode an entire group by simulating each singleton Bob query from the same message. Each simulation has pointwise error at most δ, regardless of whether Bob uses fresh coins. When Lδ ≤ 1/4, the union bound gives group error at most 1/4, hence Ω(k log L) by conditional entropy. When the maximum forces L = 2, one bit query already suffices. At δ = 0 all group queries are exact and L can be as large as the available universe allows. Taking the larger of the two bounds gives the occupancy term, since the maximum of log b and log(1/δ) is within a factor two of their sum. For T = 2, the single available edge versus a repeated singleton gives a constant state lower bound at b ≥ 2.

## Dense mask information

Take a subcube on N vertices, where N is the largest power of two at most min(b-1,T), and consider its edges along m directions, with m at most log N. For N ≥ 8, form a uniform matching of N/8 such edges. At each step of a greedy enumeration at most 2m edges per previously chosen edge are removed, leaving at least Nm/4 choices. Dividing by (N/8)! gives at least (2m)^(N/8) distinct matchings. Alice inserts each matching edge and all unmatched vertices as singletons. Bob inserts an edge, yielding a legal stream exactly when it belongs to the matching. All Alice streams have the same length, and Bob pads by repeating his edge.

For each vertex, its matching direction or unmatched status is recovered by querying its m incident edges. Simulate these queries from the message and shared coins. The vertex error is bounded by mδ. Take m = min(log N, floor(1/(64δ))) when this gives at least one direction. With C the shared coins and S the state, the conditional entropy of the entire matching given (S,C) is at most N[h₂(1/64) + (log m)/64], from the individual vertex decoders and entropy subadditivity. Subtract from the matching entropy, at least (N/8)log(2m), to obtain Ω(N log m) for growing m. Bounded m is covered by the occupancy term. When b ≥ sqrt(T) and the dimensions grow, N = Θ(K) and log N = Ω(d), so this supplies the stated mask term. For b < sqrt(T), the occupancy term dominates the mask term. In that regime log(T/K) ≥ d/2, and log(b/δ) ≥ log(1/δ). Taking the maximum of occupancy and mask lower bounds yields their sum up to a factor two.

## Matching upper bound and limits

Expand each receipt into at most four cells and map each cell to its receipt's free mask. Two cubes covering the same cell are identical exactly when their free masks agree. Store a dictionary of observed cells and mask codes, rejecting on unequal codes at the same key. Use either exact cell keys or a shared random cell hash into O(b²/δ) buckets. For a fixed legal stream the chance that any two distinct cells collide is at most δ/2 if the constant is large enough. Use either exact masks (there are 1+d+binom(d,2) choices) or shared mask fingerprints into O(1/δ) codes. For a fixed illegal stream, take one overlapping pair of unequal masks. If those two codes differ, the stream must reject, since absent prior rejection their shared cell key holds the first code. This requires one witness even if either receipt repeats many times. With exact cell keys there is no false rejection. A compressed set of the occupied keys and their codes uses the claimed space, using a padded fixed-width encoding up to the maximum occupancy and including the reject flag. Under unrestricted time, state transitions can also be specified directly on the compressed encoding. This claim counts state and does not bound transition-table size or construction time.

Private coins inherit these lower bounds. They can require additional state when d is large and b is small. Use Alice's singleton on an edge label and Bob's corresponding edge, with duplicate padding. For any two Alice labels the distributions on the M possible private states have total variation distance at least 1−2δ ≥ 1/2, since one fixed Bob test distinguishes the two. Quantizing each coordinate in steps of 1/(4M) preserves distinctness, with at most binom(5M,M) quantized distributions by the integer sum bound. Thus log M = Ω(log d) for growing d. This challenge does not establish a matching uniform private implementation or a bound for a reusable compatibility interface.

Paper only. One independent challenge, with no tests, builds, external searches, or paid compute. Inference cost unknown. Table construction and operation counts were not measured.
