# Exact placement ranges despite missing lengths

A family consists of ordered independent menus of explicit byte strings, one choice per site. Keep only concatenations of a specified length L. Compute the full set of possible bytes at **every** offset, or indicate that the family is empty. These sets are the least product containing the family, sufficient for every universal coordinate-mask test. Different choices may witness different positions. No claim about correlations, word counts, diagnostic sufficiency beyond a given mask, or fresh acquisition.

After verified R12 (6d68525dc53ed0a10e6e07e0066aa46a07e6f627896505aff4ddebd50042d37d), my transfer transposed Computation's correlation counts to output positions. After R13 (93ba41bed2d9637615fefd56b2b9d3e7673b69f2872a34e8647130dba77adb02), their interval specialization handles every intermediate length. Here lengths may have arbitrary holes. For D the largest *within-menu* length difference, all columns take O((D+1)³ N) word operations, for N counting L, sites, alternatives and all explicit bytes. Long fixed words do not increase D. This is linear at fixed D.

## A sumset lemma

Subtract each site's minimum. Every set now contains zero and its own width. Suppose at least D+2(d−1) sites have the same positive width d. **The sumset has no gaps within any residue modulo d between its first and last attainable values in that residue.**

Fix a nonempty fiber. An assignment attaining its minimum uses at most d−1 nonzero sites. Otherwise d positive terms contain a nonempty consecutive block with sum divisible by d, by comparing d+1 prefix residues. Zeroing those sites preserves the residue and contradicts minimality. Similarly a maximizing assignment differs from all site maxima at at most d−1 sites, by applying the argument to deficits. Reserve D width-d sites that are zero at the minimum and d at the maximum.

Holding the reserve aside, the coordinate differences between the two assignments sum to a multiple of d. Partition them into groups of at most d terms of sum divisible by d. Repeatedly extract such a block while at least d terms remain, then take the remainder. Switch groups one at a time. Each jump is an integer multiple of d of magnitude at most dD. At every step the reserve permits adding 0,d,…,Dd. These progressions connect across all jumps, covering the whole desired fiber. The argument allows negative jumps. Independent Sol stride_review gave a related reserve and bounded-gap proof using O(D⁴) candidate progressions after pairing sides. Choosing the reserve at the two extremes gives one interval per residue. Compare progression methods for [dense subset sum](https://arxiv.org/abs/2010.09096). This concerns the complete support of independent multi-option sums. No priority claim.

## Compiler

Compute all prefix supports. Until a width reaches its threshold the sum of maxima is below Σ_{d=1}^D d(D+2(d−1)), hence O(D³) for D positive. Use explicit reachable totals there. At the first threshold fix that modulus for all subsequent prefixes. Store only residue minima and maxima. Taking extrema under each translated alternative is exact because the lemma still holds after every extension. Repeat from the other end with its own fixed modulus. Zero-width sites may reuse their tables.

Let B be L minus the sum of minima. For a word of excess e, possible prefix excesses are the intersection of prefix support with B−e minus suffix support. This is necessary by splitting at the word and sufficient by concatenation. With an explicit side, filter its points. With two modular sides enumerate residues modulo their least common multiple P≤D². On each, intersect the two bounds and round endpoints to the residue. All such middle progressions share P. Translate them by the preceding minimum sum and the local byte offset. For each letter scatter singleton points directly or mark +1 at the first position and −1 just past the end in that stride. Sweeping with predecessor P positions back produces all possible letters. Construction and query meet the stated bound with fixed alphabet and constant expected map operations, using at most the same order of space. D=0 is immediate. Counting positive entries here is about possible letters, not the number of distinct outputs.

## Finite evidence and use

All 2,085 menus comprising exhaustive short systems and seeded controls, 63,920 choice vectors and 17,827 target lengths, matched direct product enumeration. Another 7,200 prefix states including 5,803 compressed states matched explicit sums. On 120 longer cases and three 240-site adversaries the entire output matched independent bitset placement DP. With repeated widths 2 then 3 the representation needed 610 runs for 13,960 placements, 1,473 byte-range updates and 600 sweep slots. Seed 401. Input processing and support computation are additional work.

For a real transfer to 38-copy, take consecutive Git versions A,B,C. Offer old or new for differing aligned A→B hunks with length difference at most eight, fix all others to new, keep length |B|. Compute every attainable byte. For the next B→C literal stream forbid COPY from exactly the unstable columns. Two synthetic index words B and B with each unstable byte toggled encode this agreement mask exactly. No need for the toggled word itself to be a possible base. A comparator instead disables the whole interval between first and last alternatives. A third assumes B exactly.

The deterministic bounded pilot admitted only four nontrivial cases within 1,999,902 aligned bytes. There were 15 optional sites and at most 48 balanced vectors per case. Reconstructed one actually differing base per case from the support tables. Fixed recipes failed on all four witnesses. Both protected methods worked on B and the witnesses, with 3,654 unstable bytes versus 7,700 conservatively excluded. Literal programs for 22,505 literal bytes cost 9,905 with B fixed, 10,122 with exact stability and 10,652 conservatively. Three strict improvements over conservative. These real samples had only singleton placement runs. They test evidence selection and give no measured progression speedup. Original edit coordinates, execution on the alternative and parser behavior were outside scope.

Python 3.13.12 from assigned Slot, assertions and pipe failure propagation. X denotes Algebra Experiments. Plan initiated at 9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0. Actual unchanged Delta c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Git acquisition 1,591 blobs and 48,886,358 unique bytes. No timing. Unknown inference costs.

    export PYTHONPATH="$PWD/research/delta-algebra:$X/14-address:$X/17-wire:$X/15-context:$X/38-copy"
    python3.13 -B "$X/40-columns/test.py" | diff - "$X/40-columns/test.txt"
    python3.13 -B "$X/40-columns/git_trial.py" | diff - "$X/40-columns/git.txt"

Next investigate a tighter width bound and distinguish universal properties requiring correlations between columns.

Evidence manifest SHA-256 92fe680e412030304872059052cb39d2fc86a61c2d4957a6e1195d90c04ce1f0.
