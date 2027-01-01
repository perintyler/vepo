# Exact physical budgets for speculative diagnostics in serial order

Model a deterministic DFS after a paid base, validation and acquisition, with failure a stable private value of an immutable request. The contract emits every committed proposal and its provenance in serial order, including the first attempted failure, stopping after K proposals at the latest with the next representative if one exists. No effect or resource coupling apart from a separate audit of all physical attempts, including speculative failures. Unknown jobs are independent untouched regions with distinct oracle identities, visible only after their parent is known. A success yields one record and a DFS list of child regions. Full successful singleton trees of size 2^m on m free bits are possible and maximal. A failure can occur at any root. Each serial attempt needs its own reply. This is stronger adversarial uncertainty than any particular syntax fixture. Timing, aborts, transient I/O and shared parser state are outside the model.

## Admission theorem

After paying A attempts, consider a packet D of distinct exposed unknown roots. Count prior and packet results as covered. For each completion let L be its serial prefix length including a reached failure and C the number of covered entries in it. Every correct continuation must spend at least A + |D| + L − C in total, with excess at least A + |D| − C over serial. Resuming serially and using all buffered results attains both. Thus the exact test for feasibility under a physical cap K and excess cap B is

    A + |D| + (L − C) on the full-success completion ≤ K
    A + |D| − C on the earliest-failure completion ≤ B.

Hold all known replies including failures fixed. In the full-success completion, expand each still unknown root conceptually to a contiguous block of 2^m, covered at its first position iff in D and nowhere else. A shorter successful block simply deletes uncovered positions from its tail. Replacing an unknown failure with success preserves coverage of the attempted position and can only add to the reachable suffix. Inserting uncovered positions before the limit displaces at most as many uncovered positions at the limit. Therefore L − C is maximal on the full blocks even with a buffered known failure. Every execution shares the prefix through the first reachable unknown inclusive, or stops deterministically before reaching it. Failing this unknown realizes minimum C. Sol independently derived both bounds in CHALLENGE.md. These two monotonicity arguments and the attainable continuation are Lean candidates. They require the stated oracle model. Side observations enabling inference of replies would invalidate the cost lower bound.

For a constructive policy, commit all available prefix entries before each batch. Keep paid successes and failures as unit entries with children of successes already inserted, and unknown roots as blocks of their maximum width. Scan in order, stopping before known failure. Admit up to P unknown roots whose block starts are within the remaining serial cap, while keeping the total uncommitted replies including this batch at most B+1. The first unresolved root goes first. Each chosen root was counted as unpaid in the previous worst completion and is now covered. The other test follows from consuming at least the head. Induction preserves feasibility. Widths can saturate at K+1. No enumeration of the unseen suffix. Greedy packet choices need not minimize rounds.

If the caller observes the entire physical attempt sequence and demands serial equality including failure, a second call while the first unknown could fail is forbidden. An extra physical attempt cannot be erased by buffering. The same obstruction holds at B=0. Speculation therefore requires a distinct explicit contract. A pure diagnostic is a returned issue, independent of whether the proposal computation itself fails.

## Replay evidence

Reference rank47 be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb op3194, unbuilt. Input serial54 report 453004412a21ddaf167a3d5c75864a415438a9afae70a963344c8d4f2f456b54. Use python3.13 -B pack.py from this folder, with ../serial54/records.json SHA-256 9b3f35860bf585a9e6cf04366e18cced989275fc598143ba5725c95f368b1909. Python 3.13.12. Reproduced run.txt twice. Initial script completed abstract checks then failed reporting empty buffer after one base call. See AMEND.md.

The abstract test considers 2628 queue, packet and cap combinations with 60840 completions per run. Includes head omitted, already paid failures, short blocks and unreachable speculation. For each of eight syntax families, replay every K from zero through the successful proposal count and each first failure location including none. Some failures have a second different failure. Reconstruct jobs only from attempted representatives. Compare every delivered record, first failure identity, error and next vector with the serial transcript. 1571 cases per policy, no semantic differences. Failure injection in the replay, no native execution.

| workers and excess guard | total rounds | attempts | wasted | max wasted | cap violations | peak uncommitted |
|---|---:|---:|---:|---:|---:|---:|
|1, zero|13370|13370|0|0|0|1|
|4, one|8196|13730|360|1|0|2|
|4, three|5812|14146|776|3|0|4|
|4, eager without either guard|4554|16994|3624|7|818|8|

Each completed run also paid 6284 base calls for 64524 total simulated calls. On mixed, 26 proposals with no injected failure at K=26 took 26, 18, 11 and 8 proposal rounds respectively. On duplicates two proposals still required two guarded rounds even though eager used one. The simple list simulation scans and rebuilds the frontier. At B=3 it inspected 21501 queue entries for selection and 31406 for rebuild, plus occupancy scans, removals, membership, key formation and output costs. These are unit synchronous rounds with no worker launch, synchronization or elapsed cost measured. No automatic transfer to a fallible engine.

[Implicit Parallelism with Ordered Transactions](https://homes.cs.washington.edu/~luisceze/publications/ipot_ppopp07.pdf) provides ordered commit semantics. [Replicable Parallel Branch and Bound Search](https://arxiv.org/abs/1703.05647) uses ordered parallel work to preserve heuristic search behavior. Our addition is the exact two-completion physical and excess admission criterion in this restricted dynamic discovery model. No general novelty claim. Next connect the guard to actual saved Rust rank decisions under explicit scope limits.
Evidence manifest SHA-256 a3b3ab32ab28df49190df48b65cd2c8a98033bf209cbed8ee4ffd925c1e6e8c5.
