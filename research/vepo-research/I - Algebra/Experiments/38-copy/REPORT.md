# One optimal literal program for many possible bases

On 120 Git transitions, the shortest program in this language reduced complete splice-frame sizes from 252,838 raw bytes to 121,630. Greedy cost 130,745. Ordinary zlib was stronger in aggregate at 105,482. Changing just one byte of context by prefix insertion broke 117 of the 120 fixed-base programs. Enforcing portability across both base lengths cost almost the entire saving, until changing the reference origin.

## Contract

The observation is the exact concatenation T of replacement bytes. Caller supplies the intended length m, framing and separate splice metadata. Start with one unknown member B of a nonempty family of bases. ADD appends ℓ>0 literal bytes. COPY appends ℓ>0 bytes from absolute zero-based positions [e−ℓ,e) of base followed by growing output. At the t-th output prefix end (length t after this instruction), require ℓ≤e<|B|+t. This allows overlapping copies, since each source byte precedes its own write. An opcode costs one byte and each length or end uses unsigned canonical base-128 varint. In implementation lengths and endpoints are below 2^63. No unused intermediate writes. No independent assertion of immutable identity, line stability or success of the old guard.

Let n=min |B|. Form the agreement word C through length n+m. At column i write the byte if every B||T has it, or a fresh non-byte symbol otherwise. A COPY ending at t works on the whole family exactly when

    ℓ ≤ e < n+t    and    C[e−ℓ:e] = T[t−ℓ:t].

Indeed every valid program must already have produced the target prefix at every earlier point. Every read thus addresses its corresponding B||T. Conversely the displayed conditions justify every read by induction, including overlaps. Correlations between base bytes need no separate representation here. This transfers the product projection of possible histories into actual executable instructions.

For a sharp limit take even m and T alternating ab starting with a. Bases empty and b give no agreeing column before m, so only ADD is available, costing at least m. For the empty base alone, ADD ab followed by a distance-two overlapping COPY uses O(log m) bytes for m>2. For both bases one can instead declare a tail window of length zero once and index from its beginning. More generally using the last n base bytes makes arbitrary prefix insertions irrelevant if that suffix is fixed. This changes the addressing contract. It cannot establish that edit placements still apply after insertion.

## Algorithm

This specializes [bit-optimal Lempel-Ziv parsing](https://arxiv.org/abs/0802.0835) and the [online subword automaton](https://www.sciencedirect.com/science/article/pii/0304397585901574) to an absolute end price and cross-base invariant emission. Sol copy_review independently gave a reversed suffix array algorithm with range maxima and logarithmic search. No general compression optimality or priority claim.

Build a suffix automaton of C with earliest exclusive end per state. For each endpoint price b let H=128^b−1. Scan T and retain the longest matching suffix with some end ≤min(H,n+t−1). On failure to extend (including a destination whose earliest end is too late), follow suffix links until successful or empty. The bound increases by at most one. Removing the last letter from an eligible new match gives an eligible previous match. Thus no previously dropped candidate can be needed. Suffixes within the same state have identical end positions, so they extend or fail together. This takes linear scan work per tier by charging decreases of match length against increments. A bare suffix link of a final prefix state can incorrectly admit a future occurrence, as with the first b in abb. The end test prevents that.

At every t, the maximum lengths increase weakly as b increases. Each newly available length interval has a common least endpoint price and one witnessing end. Merge these breakpoints with varint length breakpoints. Prefix cost D is nondecreasing because the last instruction can be truncated on the right, decreasing a COPY end by the same amount as its length. This preserves legality and never increases price. Only the longest length in each constant-price interval needs testing. For ADD use a sliding minimum of D[i]−i for each length tier by monotone deque. Retain predecessors and reconstruct. Given C this takes O(n+m log(n+m+2)) word operations and linear space for a fixed alphabet, with expected constant-time maps. Explicit agreement construction takes O(number of bases times (n+m)) inspections. Counting includes neither generation of the family nor acquisition.

## Evidence

Exhaustive binary base sets of size one or two on words through length three and targets through length six, plus seven directed examples. All 15,247 programs matched independent exhaustive final-instruction DP, with 28,585 decodings. Separate thresholds at 127/128 and 16383/16384, eight malformed cases rejected. Byte counts exclude outer framing identically across methods.

The bounded Git pilot uses sorted eligible paths from 17, 120 accepted transitions under registered byte caps, 1,010 hunks, 249,917 literal bytes. Shared acquisition 1,591 blobs totaling 48,886,358 bytes. Exact original splice frames decoded and applied on the original source. Comparisons charge their 2,921 bytes of nonliteral metadata, including one combined address and method byte. Payloads of every method were physically encoded and decoded separately. Combined frame sizes are calculated. The new layouts move the existing literal length fields ahead of the compressed stream. No coordinate rebase is performed on the synthetic second source LF||S.

|Method|Bytes including metadata|
|---|---:|
|Raw|252838|
|Greedy longest match of length ≥4, coalesced literals|130745|
|Optimal for S|121630|
|Optimal with no base|170355|
|Absolute invariant over S and LF-prefixed S|249064|
|Last n bytes invariant with explicit n|121890|
|zlib 1.2.12 level 9 on T|105482|

Fixed optimum beat greedy on 101 pairs and zlib on 73. It priced 1,036,491 interval candidates using 2,154,348 cumulative automaton states, emitting 21,499 instructions including 17,135 copies. All guarded methods decoded correctly within scope. Actual sharing of byte storage, parser acceptance and runtime were not tested. The next question is how to produce C directly from factored edit menus without enumerating the bases.

Python 3.13.12, clean Vepo 2bb27f6. Git d6036f206787580a4b0f6d8548b43e1579589ecf, unchanged Delta 9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0. From Slot with X Algebra Experiments, use assertions and pipe failure propagation

    export PYTHONPATH="$PWD/research/delta-algebra:$X/14-address:$X/17-wire:$X/15-context"
    python3.13 -B "$X/38-copy/tiny.py" | diff - "$X/38-copy/tiny.txt"
    python3.13 -B "$X/38-copy/real.py" | diff - "$X/38-copy/real.txt"

Inference costs unknown. Bounded serial local pilot only.

Evidence manifest SHA-256 47ae6b519f69045f62a6ed47a50e695990884511bce81df7471c0df5541fc13b.
