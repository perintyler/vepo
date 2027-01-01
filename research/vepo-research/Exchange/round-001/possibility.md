# How much does deciding edits out of file order cost?

## Claim

Fix a length m ≥ 2 literal. Choose one of two fragments at each position and concatenate in file order. An option may be empty or an opaque gap. A match in a known region fails (F). Otherwise any gap gives unknown (U), else pass (P). This abstraction deliberately refuses to guess through a gap. It need not detect every inevitable failure.

After a fixed prefix of decisions leaves k maximal assigned runs, the number of distinct residual verdict functions is at most

    2 [m² + (m−1)(m−2)/2 + 2]^k.

For m a power of two, **m^(2k) residuals are necessary** on some binary files without gaps using only 4k log₂(m) choices. Thus even a single short literal can force exponential ordered width. Source order has only one entering pattern state and a gap flag, hence width at most 2m+1. This is a cut bound for all remaining answers. Finding just one passing completion in a freely chosen order has no such lower bound.

## Proof and method

Use a prefix matcher with state q equal to longest suffix matching a proper pattern prefix and a sticky match state. A gap resets nonmatches to zero. Each assigned run acts as a function on these states. Compose neighboring functions when an edit bridges two runs. Record a global gap bit. A definite internal hit absorbs everything. Thus equal records always give equal verdicts on every completion.

A run without an internal hit can complete an incoming match only at its initial known segment. Let s be the longest proper suffix of the pattern prefixing that segment, possibly empty. Every candidate completion is itself a suffix of the pattern prefixing s. Test whether the corresponding preceding pattern prefix is a suffix of the incoming matched prefix. This gives at most m hit sets. On survivors the outgoing prefix length is determined by the run alone unless that final prefix extends into the preceding context. That requires a gap-free run spelling an interior substring of the pattern, with at least one character on either side. There are at most (m−1)(m−2)/2 distinct nonempty exceptions. The empty identity and absorbing match add at most two. A gap precludes the exception and preserves the bound. Multiply over runs and include the gap flag.

For the lower bound take the literal 0^m. Encode each assigned run as 0^a 1 0^b, with a and b independent in [0,m). Give each end an unresolved adjacent probe emitting 0 to m−1 zeros. Separate neighboring probe pairs by a fixed 1. Encode each length by log₂(m) optional blocks of powers of two, attaching separators to both alternatives of an adjacent bit. Two different vectors have an endpoint with values x < y. Give that endpoint m−y probe zeros and every other probe zero. Exactly the larger value there causes a hit. Distinct vectors therefore induce different functions. This construction also explains the failed first fixture. Separating a probe from its own endpoint destroyed its distinguishing power.

The implementation folds equal child pairs backwards at each layer. By induction on suffix length those pairs name exactly the distinct residual functions. A bit is essential precisely when some reachable pair there differs. This discovers exact support without a scope declaration. The diagram retains levels to charge every selection. A full reduced multi-terminal ordered decision diagram (MTBDD) can skip equal branches. This can save many nodes. For additive nonnegative integer costs, signed rewards and a budget B, a common suffix preserves dominance and smallest original mask among equal points. Keep strictly improving gains by cost. No more than B+1 points survive per state, but powers-of-two costs with equal gains give 2^n nondominated points when the budget permits.

For total alternative bytes L and observed alphabet size A the prefix table uses O(m(A+1)) cells and actions take O(m(L+n)) work. With E raw arcs and peak runs K, Python tuple slicing and hashing cost O(E(m+K)) expected operations plus O(nK) for interval maintenance. Layer storage uses O(E) arcs plus O(WKm) temporary map cells at peak raw width W. Counting or a verdict query takes O(E) or O(n) arithmetic steps respectively. At most E(B+1) candidate visits and O(E(B+1) log(B+2)) sorting work suffice, with O(W(B+1)) rolling labels. Masks and path counts may need O(n) bits. One concrete file can be updated by caching composed maps in a balanced tree in O(m(length of replacement + log n)) work. This is a theoretical bound for a fixed selection. The family compiler here rebuilds on change.

## Evidence

Private Delta vfr-1219-possibility. Input 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, implementation b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5. Clean CLI and MCP 2bb27f6, Python 3.13.12. Four direct unit tests passed. Configured Rust check pending shared host headroom at freeze. No build claim.

Wave 9 recheck traversed each of 4,096 masks in three graphs. A single OR as rule, as reward and the separate singleton control gave 8,190, 46 and 24 edges respectively. The first two encode the same predicate in different channels.

The corrected suite compares 80 case/order combinations, 171,789 mask evaluations including repeats, with exhaustive concatenation, support flips, a truth-vector MTBDD and exhaustive frontiers. Zero discrepancies. P 41,005, U 1,254 and F 129,530. Wave 9 explicit rule plus its separate optimizer agreed on all 78 cases up to 12 bits. Triple optional a versus aaa defeats all weight-at-most-two tests. Reversing a tied pair preserves original mask 1. Here are raw and quotient arcs, reduced nonterminal nodes and cumulative retained Pareto labels including the root.

| Input and order | Raw | Quotient | MTBDD | Labels |
|---|---:|---:|---:|---:|
| 12 inert edits, source | 24 | 24 | 0 | 56 |
| 12 real groups, source | 42 | 42 | 1 | 81 |
| 6 adjacent pairs, source | 56 | 56 | 12 | 104 |
| Same, first ends first | 388 | 388 | 126 | 335 |
| Two probes per run, source | 114 | 98 | 24 | 236 |
| Same, assigned runs first | 2426 | 1544 | 510 | 1316 |
| 256 pairs, source | 2556 | 2556 | unmeasured | 10114 |

The last row independently checks 3^256 passing masks and the exact tied optimum by closed form, without enumerating 2^512 masks. Two fresh Sol reviewers independently checked the single-run count (126 binary literals, 13,044 extensions) and challenged the cut theorem (256 distinct rows over 65,536 masks, 55,536 failures). The second review exposed my erroneous separator placement through disagreement with the first fixture. Both attempts are retained. Initial native harness also incorrectly required grep exit 0 on absence. Replay now requires exit 1 and empty output for absence, with a positive control.

For crates/vepo-direct/src/source.rs, group 13 non-equal line opcodes into 12 by combining the last two. No inferred semantic legality. Searching for the old signature fragment fn lookup<T> requires only bit 2. Discovering that in source order scanned 30,267 alternative bytes, made 393,471 matcher transitions and 22 map joins. An explicit rule on the discovered singleton would be cheap too. At budget 8 the artificial scoring picks mask 2902, cost 7, gain 18. The original, updated and mixed bytes were independently read and checked by native Vepo grep, with fn lookup present in all three. The mix was stored as research/possibility/selected.txt to keep the original Rust file intact. This verifies the bounded literal observation only. No extrapolation to buildability, arbitrary regexes or hidden inputs.

## Prior art and replay

The single-run argument is a rediscovery of the structure studied by [Gusev, Maslennikova and Pribavkina, Theorem 1](https://arxiv.org/pdf/1304.3307). [Bryant](https://people.eecs.berkeley.edu/~russell/classes/cs289/f04/readings/Bryant%3A1986.pdf) gives ordered graph reduction and [Darwiche and Marquis](https://arxiv.org/pdf/1106.1819) distinguish succinctness and tractable queries. The optimizer is standard forward labeling as in [Multiobjective network models, §6.1](https://arxiv.org/pdf/1802.08637). The synthesis here is an explicit cut bound with holes, simultaneous endpoint probes proving a matching exponent, and native byte-to-support accounting. No priority claim.

From the assigned Slot run

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/cut01"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

Evidence manifest SHA-256 4ae3f8adc6ebe832fd37418d77eeb1e32f996d91dac018ee5596e0e50d95b1c9. PLAN.md and BOUND.md record limits. Counts are operations, not performance benchmarks. Inference and peak memory costs unknown.

The real support was a singleton. What if one change controls many distant fragments? Can a missing occurrence certificate localize interactions across repeated choices even when nearly every choice stays live?
