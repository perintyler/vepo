# Peak lookup misses during a file migration

Suppose the lookup results for two versions are cached. Change one differing Rust file at a time from the first version to the second. Which order minimizes the **largest number of lookups matching neither endpoint** at any step?

The saved [orders and certificates](migration_plans.json) prove the minimum on five pairs of overlapping Vepo histories. The model is the transitive spelling observer of [DICTIONARIES.md](DICTIONARIES.md). It records per-file bags of complete function bytes including duplicates and absence, follows recognized calls by terminal spelling and retains parser recovery. A cache miss counts once per starting spelling at each step. Intermediate answers do not enter the cache. This is a syntax cost. It implies neither a compiler action nor a working migration. Intermediate file selections can be invalid Rust. No selected Rust source is run or written.

|Pair|Files changed|Starting spellings|Peak in sorted order|Minimum peak|
|---|---:|---:|---:|---:|
|021|151|2997|2461|2317|
|402|46|1919|1467|1326|
|513|56|1766|1342|1142|
|604|80|1919|1467|1259|
|615|73|1766|1342|1155|

## Usage

From the repository root use Python 3.13 with assertions enabled and the cached dependencies in REUSE.md. Use trusted, bounded inputs. Each invocation reads the source snapshots through Vepo and builds a temporary C parser. The checker can verify an order without running the search.

    research_dir=research/possibility
    set -o pipefail
    python3.13 -B "$research_dir/migration.py" --all --check "$research_dir/migration_plans.json"
    python3.13 -B "$research_dir/migration.py" --all | diff - "$research_dir/migration_plans.json"
    python3.13 -B "$research_dir/migration.py" --pair 021
    python3.13 -B "$research_dir/migration.py" --refs "$old_full_id" "$new_full_id"

The two endpoint projections contain tracked .rs files under crates. Absent and empty are equivalent. The order gives the paths to replace. The misses array starts with the original endpoint and gives the cost after each replacement. Equal lower and upper values prove optimality. Otherwise the returned order is a feasible upper bound. The checker recomputes the costs and bounds for the selected pair or pairs. The work field is informational and the checker reports its own work. Use a JSON reader with arbitrary-precision integers.

## Reduction

For each starting spelling compute its set A of observed file digits on the old endpoint and B on the new one. Propagate local read masks backward on enabled edges to a fixed point at each endpoint. If a source agrees with an endpoint on its observed digits, deterministic replay follows exactly the same calls and returns identical results. Conversely a changed answer at a revealed digit distinguishes the trace. Thus if S is the set of new files, a miss occurs exactly when A intersects S and B has a member outside S. A nonconstant trace has a first differing observation common to both read sets.

This is a directed hypergraph cut. Even roots with the same two-element A and B can encode every undirected graph edge, giving ordinary cutwidth. The scheduler uses reverse greedy insertion at the beginning of the order. At each step it chooses the smallest cost change, breaking ties by file number. If a lower-bound probe exposes a possible improvement, it tries a prefix containing all forced new files and at most one additional beneficial file. It greedily extends that prefix in both directions.

## Checking the proof

The search takes the largest gap between distinct sizes of B including zero, then intersects the B sets above the gap. This is merely a heuristic for finding a useful set C. The certificate stores C as a bit mask over sorted changing paths, starting at the least significant bit. Any nonempty C works for the argument.

Just before C is first completed, one file b in C is missing. Every other file in C is new. Check each possible b separately.

* A root with A meeting C outside b and B containing b must miss.
* A pair of remaining roots i,j contributes at least one more miss if A of i meets C outside b, B of j contains b and some file outside C belongs to both B of i and A of j. If that file is old, i misses. If new, j misses. The checker requires distinct roots within and across pairs for this b and excludes the directly charged roots.
* The lower bound must hold for every choice of b. A missing pair list contributes only direct charges. The empty C gives only the trivial lower bound zero.

Pair-list keys are one-based file numbers of b. Root indices start at zero in sorted spelling-byte order. The verifier also checks the full path permutation, scores every prefix and validates the first peak by independent closure on its selected file mask. Both search and checking use the same endpoint extraction. Short pairs can leave gaps when a dependency requires a longer path.
