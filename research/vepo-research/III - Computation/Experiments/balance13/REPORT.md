# A conservation law for exact prefix search followed by trace validation

Model prompted by guarded child fb3b40e3f9634ada181b39f6e5279076bc4253696f30b4d7ad9880cd45d27573. There is a precise limit to saving work by sharing prefixes after building the binding index. Retained comparisons have a different law. Even when the number of fresh probes stays fixed, arrival order alone can change the retained count by an unbounded factor.

## Exact charge

Start with an empty index. Insert m length-L strings containing n distinct keys. All targets succeed, no eviction or rollback. Probe a freshly delivered character once per compared or routed position through the first mismatch or duplicate end. A miss at an empty root costs zero. In the final expanded trie let T count nonempty prefix positions, once per distinct prefix. The first key creates L positions. A new key with longest previous overlap d costs d+1 fresh probes and creates L−d positions. A duplicate costs L and creates none. Thus fresh probes P satisfy

    P + T = mL + n − 1.

Certify one full anchor under a product of masks. On a successful all-demanded run with one membership per remaining trie position, V = T−L. Hence

    P + V = (m−1)L + n−1.

This charge counts two types of events, each with coefficient one. It gives no equivalence in cycles. No arrival or validation ordering can improve this sum under these rules. Nor does a common permutation of coordinates change it. Sol independently derived the identity and the warm correction in CHALLENGE.md.

For a subset or short-circuit define W as the actual positions checked together with the known anchor path. With no rechecks, subtract exactly T−|W| from the all-demanded sum. For complete accepting paths to k demanded distinct leaves including the anchor, that deficit is at least n−k and at most (n−k)L for L positive. These bounds are attained by distinct terminal or initial symbols when the alphabet permits. Warm retained trie T0, final trie T1, f fresh distinct keys, m arrivals, certified positions C within T0, demand R. Count prefix positions as sets. For T0 nonempty, split the correction into retained evidence newly needed and new evidence unused.

    P + |R ∖ C| = mL + f + |(R ∩ T0) ∖ C| − |(T1 ∖ T0) ∖ R|.

These are statements about complete successful inserts. With 000 retained, an abandoned 001 then a new 001 spend six fresh probes for just three committed probes. Failed attempts must be charged separately. Session admission and holding an index across requests are separate choices. The Vepo prefix prototype rebuilds its binding index.

## Which bytes come from memory?

Let I count branching vertices in the final trie, including an actually branching root, h the number on the anchor. Suppress unary chains. For n≥1 the number of explicit child labels at branches is n+I−1. On complete acceptance the number of non-anchor literal checks B is n+I−1−h. With U remaining unlabeled positions tested, V=B+U. Therefore

    P + U = (m−1)L − (I−h).

This small saving in fresh and unary source references can be dwarfed by reading prior operands. For branch v let t(v) count arrivals below it, r(v) the initial run taking one child in the local subsequence. The first different child creates the branch via a retained character comparison. Every subsequent arrival under v routes without that comparison. Summed routed probes H and retained references J satisfy

    H = Σ_v (t(v)−r(v)−1),     J = P−H.

For each branch r is between one and the largest child population. All minima are achievable simultaneously. Recursively order each child's subsequence, take one arrival from each child, then append their remaining subsequences. The local orders are preserved. All maxima are achieved by concatenating child subsequences with a largest child first. For one copy of every binary L-bit string, n=2^L, T=2n−2, P=nL−n+1. Every level contributes n to total branch populations. Hence J ranges from n−1 to nL/2. This is a factor of order log n in retained reads alone. It does not authorize changing a fallible acquisition order. The prefix insertion identity and simultaneous extremal orders are Lean candidates.

## Strong comparison and tests

A strong alternative computes a full content digest for each arrival and compares each equal-digest candidate exactly. Under one bucket per distinct string with no unrelated candidates, it spends (m−n)L fresh plus (m−n)L retained comparison probes and (n−1)L mask tests. Its fresh comparisons plus mask tests total (m−1)L. Its extra (m−n)L digest bytes over one digest per distinct key may justify the radix approach on repeats. An already authenticated digest on acquisition can invalidate even that advantage. These are modeled post-acquisition costs. They exclude hashing internal work, acquisition itself, mandatory text checks, allocations, earlier retained anchor discovery, exact session copies and map traffic. Neither counting this baseline nor changing lookup order removes authenticating each independent provider event.

On the 64 distinct identifier fixtures of prefix12, P=68550, J=68421, U=315 and B=120. P+U+B=68985 against 68922 for digest-first. Both conventional bindings digest 70016 bytes downstream. The reduced validator removed a second scan under a fixed binder, but the large additional J argues against assuming a net win versus digest-first. The early variant gave 888, 759, 67347 and 120 respectively. On 64 identical 64-byte buffers both schemes make 4032 fresh and 4032 retained comparisons. The indexed binder needs 64 downstream digest bytes versus 4096 with per-arrival digesting. The two stages must be compared jointly.

balance.py independently simulates uncompressed links and counts actual routing against the formulas. All 66429 ordered ternary length-two workloads of one to five arrivals passed, with 199287 demand selections. For all 2001 multisets the recursive orders attained the exhaustive extrema. At 1024 binary keys, fresh probes stayed 9217 while stored references ranged from 1023 to 5120. comparison.py verified the combined identity on four native all-hit records, exercised three warm corrections, the rollback control and an overlap sweep. These deterministic counts reproduced twice.

[Engineering Parallel String Sorting](https://bingmann.github.io/2013/parallel-string-sorting/1403.2056v1.pdf#page=3) relates distinguishing prefixes to common prefix lengths. [Adaptive Radix Tree](https://15721.courses.cs.cmu.edu/spring2016/papers/leis-icde2013.pdf) describes path compression and lazy expansion. The additional calculation here couples insertion and projected validation and separates prior-operand reads at emergent branches. No general priority or timing claim.

## Replay

No new Vepo edits in this experiment. Verify SHA256SUMS then evidence.sha with shasum -a 256 -c and check the adjacent prefix12/remote.log against versions.log. In this directory run with pipe failure propagation.

    python3.13 -B balance.py | diff - first.txt
    python3.13 -B comparison.py | diff - comparison.txt

Next determine whether an authenticated existing byte stream can safely carry its mandatory receipt across a byte-preserving projection so neither secondary digesting nor prefix search is needed on distinct inputs.

Evidence manifest SHA-256 905185e77eb0e0a58a23c0a63171d1b3c7918689d9564445b5a5081d5a6bcf49.
