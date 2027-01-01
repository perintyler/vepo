# A cheaper stopping rule for Vepo ancestry

Saved Algebra c20f08c8dfcc2d7edcc1a14727fd0154d197b56f7a20673ef44e4a26bf4898c4, op 3094 from 1e41e54fc834442af5287009e2794b5e48f05b159c94cf08c3e6309ac9905f36, clean Vepo 2bb27f6 and pinned Git d6036f206787580a4b0f6d8548b43e1579589ecf. The only edited Slot file is crates/vepo-core/src/store/ancestry.rs. This research Delta changes the ordinary loader for a pair of distinct inputs. It has not been published or merged.

For a word over two distinct IDs, preserve its ordered maximal inputs, its comparison ID using all multiplicities, and its comparison ID after deduplication and filtering to maxima. A comparison uses minimum sum of unit shortest distances then lexical ID, absent when fewer than two inputs or no common ancestor. The latter score is for planner use and the former for repair. Assume an immutable valid finite DAG with readable parents and representable ordinary scores. As with earlier cuts, this is not eager validation. An error or malformed edge in an unopened row can go unseen. No substitution of published IDs or inputs, provider availability or future requests. A different word can require more of the same graph.

## Proof and work bound

Given a partially loaded union graph, a pending vertex has known incoming edges and an unread parent list. Compute distances to every discovered node by two breadth-first searches. If either input is already a strict ancestor of the other, comparability is settled by acyclicity. Otherwise require the two inputs to reach the same pending set. A new path between them would first leave through a pending vertex reachable from its destination, producing a cycle. Thus the planner list is known.

Let h_i be the closest distance to any pending vertex from source i or infinity. Every new path using an unread edge costs at least h_i+1. For weights w, stop only with some known common candidate costing strictly less than both w_i(h_i+1). Every score requiring any unread edge loses even if its other contribution is zero. Every possible tied winner thus has its distances already available. Require this independently for actual multiplicities and for two unit weights when two heads remain. Uniform scaling permits reusing a check. Missing incumbents cause fallback. The new checks use saturating arithmetic. If the bound or candidate saturates, strict comparison can only decline an otherwise useful stop. Original scoring still assumes representability.

Fresh Sol rust_early_review independently confirmed the maximality and first-edge proofs, including the need to guard against missing candidates and unseen provider errors. Compare [Fagin, Lotem and Naor's threshold methods](https://www.cse.iitb.ac.in/~soumen/readings/papers/Fagin2003jcss.pdf). Here a graph traversal reveals paths out of order per source, so the threshold uses every **first unread edge**, including possible shortcuts to known vertices. It also needs a separate certificate for maximality.

Try after 2,4,8,… expansions when at least two vertices remain pending. Keep the earlier common-exit checks. Attempt only with at most four revealed edges per expanded vertex on average. Thus every attempted prefix of k expansions has at most 2+4k vertices and 4k edges. The total certification work is linear in expansions by the geometric sum. This controls worst-case work and permits failed attempts. Real cost includes extra allocations, edge visits, comparisons and one edge counter during discovery.

## Evidence and ablation

Read the 469 Git commits reachable from the pinned tip, with 106 merges, each having two parents. Use those parent pairs and three tested orders of all adjacency lists, with weighted words as below. This models Vepo's parent graph on genuine Git topology. It is not a recording of user compose requests. The standalone Rust replay instantiates each exact in-memory implementation with rank-ordered numeric IDs, an infallible parent function and a lookup counter. The SQLite and HashId wrappers are omitted. Compared ordered maxima, planner choice and effective repair choice for all 954 words. No differences. Separate Python shortest-distance comparisons against full uncut graphs verified the scored outcomes. Final Rust lookup counts agreed with the independently instrumented Python model in all nine cells.

|Order|Weights|Old parent reads|New|Earlier stops of 106|
|---|---|---:|---:|---:|
|Git|1,1|7599|3338|70|
|Git|7,3|7599|3593|68|
|Git|257,1|7599|5755|23|
|Reversed|1,1|7508|3356|68|
|Reversed|7,3|7508|3904|64|
|Reversed|257,1|7508|7508|0|
|Sorted|1,1|7585|3325|70|
|Sorted|7,3|7585|3852|67|
|Sorted|257,1|7585|7029|9|

At equal Git weights, 4,261 fewer parent calls cost 354 attempted extra certificates with 11,049 modeled in-memory BFS edge inspections. Per-candidate relaxed and acyclicity-aware bounds would have used 3,322 and 3,306 reads respectively. With 257,1 reversed, the simple rule offers no saving and incurs substantial extra scans. The more expensive eligible-pending bound would reduce 7,508 to 3,273. These measurements justify investigating adaptive choice. They provide no timing or end-to-end speed claim.

## Replay

Guarded edit and explicit sync. CLI reads checked bytes and modes on all 101 overlays, and the MCP digest matched. Host rustc 1.93.1, Python 3.13.12. Host lockfile difference warning. Configured workspace formatting and core all-target Clippy passed. Five selected ancestry tests passed, 47 other core tests filtered. Dependents had no other matching tests. The exhaustive test compares all four-vertex DAGs in one topological order and all nonempty ordered lists through length four to a matrix oracle, including ID ties and comparable cases. Two new controls stop at four reads on asymmetric exits and require a deeper read at 7,1 despite stopping at eight for 1,1. Full workspace suite unverified.

From Slot 19 let ID be the exact revision, AG this evidence directory, and AF the sibling 26-frontier. Use the shared local sequence for Rust, assertions and pipe failure propagation.

    (cd "$AG" && shasum -a 256 -c EVIDENCE.sha)
    export CARGO_BUILD_JOBS=2 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 RUST_TEST_THREADS=1
    CHECK_CHANGED_FILES=crates/vepo-core/src/store/ancestry.rs vepo check "$ID" -- store::ancestry:: --test-threads=1
    export PYTHONPATH="$PWD/research/delta-algebra:$AF"
    python3.13 -B "$AG/gated.py" | diff - "$AG/gated.txt"
    python3.13 -B "$AG/replay.py" | diff - "$AG/replay.txt"
    python3.13 -B "$AG/audit.py" | diff - "$AG/audit.txt"

The next problem is eliminating repeated certificate scans or obtaining an exact low-cost bound for skewed inputs. A second problem is using the same uncertainty model to choose which graph row to read next.

Evidence manifest SHA-256 99d87c7466eae4af4e657bbd04b0e401c0b994f5614b8940c0b1ff13a0320481.
