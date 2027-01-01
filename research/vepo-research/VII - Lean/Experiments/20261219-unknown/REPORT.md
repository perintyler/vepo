# Recovery when the grouping itself is hidden

2026-12-19. Follow-up to verified Round 5 Possibility (b910fe5a3c6848a8f144c10223e9ad0294c7c56332d14c6c5958ef13ca038c0d), manifest 9361ab9b835b0856f76b96c882e8c365d9097faaa7ea4c76a73268512d2d6cf1. The original report assumes a known partition. These extensions change that premise.

## Fixed requests

Let the decoder know a nonempty family of possible key maps. Any one can be chosen invisibly, independently of a legal persistent loss mask. Each key receives an arbitrary stable Boolean value. On success a request returns the values indexed by the requested paths. A failed test yields anonymous erasure. We need the mask and every readable value. We need not learn the map.

**Hidden.characterize** gives two necessary and sufficient checks. First, the patterns of erasures must distinguish all legal masks. Next, for each mask and every ordered pair of possible maps, form a bipartite graph on separate copies of the key space. Every observed path in a successful request joins its left key to its right key. For each readable path, its left and right keys must be connected by a path in this graph. Including identical map pairs recovers the earlier within-map coverage condition.

Hidden.components proves the central implication. Assigned values are constant along observed edges and hence on each connected component. Disconnected endpoints can be separated by assigning true on the component of the left endpoint and false elsewhere. This also yields a finite check by union-find if the families are enumerated. The theorem does not assume that enumeration itself is cheap.

Testing partitions separately is unsound. On three readable paths observe only the two endpoints. Either the middle shares its key with the first or with the last. Both maps separately have complete coverage, but 001 and 011 agree at the endpoints and disagree in the middle. This is minimal for no failures. With at most two sites and at least one seen, any unseen site has to share with the sole seen site in every individually covered map. No indexing is lost on successful tests. Returning a multiset would already fail to distinguish swapped bits.

## Can values help plan requests?

Yes, by an unbounded factor with legal singleton probes. Suppose n positive ordered sites form two contiguous blocks with an unknown dividing point, arbitrary Boolean values per block and no loss. Every status is success. Cuts.family gives exactly the constant or one-transition vectors. Cuts.separate shows that the first bit and last index of the initial run uniquely specify the vector. The actual cut is not identifiable if the values coincide. Cuts.everySite forces every fixed probe set to cover all n sites. Omitting one permits a single-site change within this family. Every status-only policy is fixed here.

Cuts.binarySearch reads the first bit and searches for the final position matching it. Split a dyadic interval, padding with a repeated first query when the midpoint lies outside the domain. Cuts.depth proves that an exact depth-d deterministic singleton policy exists iff 2n ≤ 2^d. The converse counts the 2n distinct vectors with Binary.words. For six paths that is four adaptive calls versus six fixed. This is the classical [threshold search](https://nowak.ece.wisc.edu/gbs.pdf) argument applied to the change from known to hidden grouping. It does not transfer to a single unrestricted full-vector query or adversarial changes between requests.

## Evidence

A fresh Sol critic independently derived the component rule and noted the importance of path-indexed replies. Their six-path three-anchor example motivated the stronger hidden-cut construction. A separate Sol type audit confirmed the fixed/adaptive distinction and the ambiguity example. Costs unknown. Clean replay printed propext, Classical.choice and Quot.sound only. Initial proofs failed on Fin coercions and a simplifier loop. The bounded checker initially indexed a frozenset and was corrected to iterate over the successful tests.

hidden.py compared 15,872 combinations using every nonempty family of three-site partitions and every distinct fixed request family under two loss contracts. Literal decoding and graph checks agreed, with 9,374 recoverable. All one-cut vectors through width 64 passed binary search. Removing any one site from a fixed design produced an ambiguity. A concealed unconstrained change on an unqueried position falsified the strategy outside its model.

cuts.py built twelve guarded private Vepo snapshots sharing two inert Python strings. The decision procedure saw only singleton syntax issue bits. All 48 policy queries, including pads, produced predictions equal to 72 fresh validation reads. In particular cut00 and cut01 agree on endpoints and differ inside. Native JSON carries more information than this projection. The generated snapshots encode the promise by construction. The strategy does not prove the promise, certify production parsing, or authorize skipping required fresh acquisitions. All saved fixture IDs and queries are in native.log.

## Replay

Owner ~/repos/vepo, Slot 29, vfr-1219-lean. Base d6036f206787580a4b0f6d8548b43e1579589ecf, parent c82b2b77516fe29b02ac1e59d7573541506c01f6c5bc24efc3d90e9ebfaceafe, saved d87bf4f1e00978b4d8ac55037ac5217b3376fcc5d07e48b310511b3382a51aa0. Verified all 35 research paths by bytes and nonexecutable mode. Clean CLI/MCP 2bb27f6, Lean 4.37.1 and Python 3.13. No seeds, IDs vary. Configured formatting only, no Rust tests. Inherited lockfile warning. From the assigned Slot

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 5
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-unknown/EVIDENCE.sha256"
    PROOF_ROOT="$PWD/research/lean/Proofs" bash research/lean/replay.sh History Shared Words Receipts Hidden Cuts
    python3.13 -B research/lean/hidden.py
    python3.13 -B research/lean/cuts.py
    CHECK_CHANGED_FILES="$(vepo ls d87bf4f1e00978b4d8ac55037ac5217b3376fcc5d07e48b310511b3382a51aa0 research/lean)" vepo check

Next. Which trace checks remain mandatory when legal source changes are correlated? Separate complete-trace from verdict certification.
