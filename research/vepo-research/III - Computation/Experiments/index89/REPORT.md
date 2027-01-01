# Advice versus access for two-edit structural reuse

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. For the concrete interval family below, giving an arbitrary s-bit parent index with free read access reduces the minimax worst-case exact raw byte probes to Θ(n/(s+1)) for 0 ≤ s ≤ n/8 and n ≥ 8. No other input-dependent information is free, including pins or preprocessed query addresses that reveal payload. The result concerns the names86 key, with scalable input size limit. It is unrelated to runtime of a general verifier or the number of reads needed to prove availability.

## A real edit reduction

Take package p followed by LF, then n pairs of Go declaration lines. Each line is the bytes of var qx int // followed by a single payload byte and LF. The first payload of each pair is independently space or period. The second is always space. Each variable is one raw byte in its own fixed record. All qx are selected complete names. For nonempty [i,j), insert one fixed space-payload line with qy instead of qx just before pair i. Delete the second line of pair j−1 in original coordinates. The query descriptors are independent of the parent bits. Even positives change raw bytes. The ordered key gives the same fixed-length factor for the inserted and deleted lines. It retains each payload literally. Equality holds exactly when shifting the intervening sequence of line factors by one line preserves it with a space-payload factor injected at the left. By induction from the leftmost position this holds exactly when every payload in the interval is a space. All parents and children meet the classifier rules. This is a syntax-family construction, with no Go type correctness requirement.

## Matching bounds

For s positive partition by blocks of width ceil(n/s). One flag per block records presence of any period. Read individual payloads only in the at most two partial blocks. For s zero just scan. The cost excludes reading flags, which can take Θ(s) bit inspections, and includes raw probes. Setup needs a pass over the payload.

For a lower bound take k=2(s+1) groups of even size B=2 floor(n/(2k)). Pad the remainder with spaces. Each group has exactly one period at any of B positions. Ask the k fixed first-half queries. Suppose worst-case cost is t. Fix one advice string. Concatenate the k adaptive query transcripts, resetting the algorithm between queries, and encode only the global probe ordinals that first discover a period. To decode, simulate the deterministic queries with this advice. Constant frame bytes are known. Repeated probes across or within queries use the decoder's cache. Every fresh variable probe is space except at a marked ordinal. Thus the decoder recovers the j discovered positions and all query answers, including the half containing each period in every undiscovered group. Give an additional within-half offset for each of those k−j groups. This injective description works even when a query probes another group's payload and when lengths depend on previous answers.

Consequently each advice class contains at most

    Σ over j=0..min(k,kt) of choose(kt,j) (B/2)^(k−j)
    ≤ (B/2)^k (1+2/B)^(kt)

parents. Cover all B^k parents with at most 2^s classes. Taking logs yields t ≥ (1−s/k) ln(2) / ln(1+2/B) ≥ B ln(2)/4. B is of order n/(s+1) in the stated range. The counting proof and literal reduction are candidates for Lean. Sol independently verified the transcript reconstruction and required genuine changed positive sources, supplied by the inserted qy. Fixed worst-case zero-error random tapes can be fixed simultaneously on this finite input set. Expected-cost or nonzero-error models require further argument.

## Relationship and measurements

The argument specializes systematic access lower bounds, related to the range minimum reduction in [Bille et al. section 6](https://hwv.dk/pdfs/timespacetradeoffsforlongestcommonextensions.pdf) and the bit versus word model in [Kosolobov](https://arxiv.org/abs/1611.02891). Our output is one equality bit for two real edits. We give the packing directly instead of assuming that a lower bound for an index-returning query carries over. No broad novelty claim.

For n=1 through 4, exact adaptive optima without advice are 1,2,3,4. With a single arbitrary advice bit they are 0,1,1,2. Enumerate subsets up to complement and for each interval and residual subset minimize worst-child depth over all varying bit probes. The largest search uses 655360 cached states. The simple one-flag scheme has maxima 2 and 3 for n=3 and 4, illustrating the constant-factor gap. Across 76384 queries on exhaustively small and seeded larger inputs the flags always agreed with full classified child keys and actual interval truth. At n=32 the same 10032 queries cost 66464 raw probes with no advice versus 20536 raw probes and 13034 flag examinations for eight flags. With all 32 flags the 66464 examinations are purely metadata. A bit count is logical storage, independent of Python container overhead. No native parses.

## Replay

Python 3.13.12, seed 891. Run python3.13 -B test.py here. Two identical outputs. Tables show total probes, maximum probes, flag examinations and query count. Next address arbitrary bounded displacements using local periodicity.
Evidence manifest SHA-256 d9529f70e308542592ff5fac2735daaa6b6f67442fd5b18ec81be768d99fa7e3.
