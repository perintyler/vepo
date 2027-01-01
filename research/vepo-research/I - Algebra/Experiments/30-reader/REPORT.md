# Verifying advice without trusting a worker's graph

Research API in research/delta-algebra/row_hint.py at 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538, from c20f08c8dfcc2d7edcc1a14727fd0154d197b56f7a20673ef44e4a26bf4898c4 on Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI/MCP 2bb27f6. This turns the scheduling theorem in 29 into a byte protocol. Like [certifying algorithms](https://people.mpi-inf.mpg.de/~mehlhorn/ftp/CertifyingAlgorithms.pdf) the receiver checks a witness. Here the witness directs trusted reads of just part of the input. The receiver derives the answer locally. The worker supplies neither result nor graph facts.

ROW_HINT.md specifies the contract, bit layout, proof and bounds. Two trusted distinct tip IDs with positive multiplicities, immutable complete finite parent DAG, arbitrary new names in completions. Return maximal ordered tips, planner and raw choice (sum of distances with least-ID tie), abstaining unless every completion agrees. Proof uses a single hypothetical target at a time, including possible consequent improvement of the incumbent. Independent Sol reader_review obtained this characterization. Partial DAGs with three labelled vertices and a possible fresh sink were checked by enumerating complete graphs and independent Floyd-Warshall evaluation. All 1,332 distinct grouped observer cases agreed. Tests also cover missing and cyclic provider data, 401-digit weights, a single read on comparable tips, changed bindings and disconnected roots. The verifier assumes honest reads and excludes provider error traces on unread rows.

## Real bytes

For 106 ordered merge-parent pairs among 469 actual Git commits, retain the smaller of two irreducible subsets from 29. Production used 3,338 logical source rows and 7,060 proof calls including irreducibility audits (468,380 vertex occurrences, 583,487 arcs). Frames totaled 439 bytes exclusive of the query and outer framing. All 106 accepted, 1,145 callback reads and 1,545 arcs, 104 strict improvements over the geometric prefix. Savings concern receiver reads. With one producer and r new readers starting with empty caches, unhinted readers alone would spend 3338r fetches versus 3338+1145r including production. Break-even on these units starts at r=2. Shared caches, computation, metadata and transport costs can change this conclusion.

First receiver rejected all 3,512 individual bit flips at a cost of 50,176 reads. An invariant made all those reads unnecessary. Count set bits outside the fourteen count bits. Each scheduled row contributes exactly one, so a single flip anywhere violates equality. Follow-up preflight rejected all 3,512 before any read. This is an error check with no assumption that the sender follows it.

|Challenge|Trials|Accepted correctly|Reads|Reads on refusals|
|---|---:|---:|---:|---:|
|Adjacent unequal payload bits swapped|419|2|6906|6780|
|Reverse parents in every row|106|51|881|695|
|Reverse queried tips|106|11|1008|824|
|Change multiplicities to 257 and 1|106|101|1145|196|
|Use next query cyclically|106|22|870|764|

Every accepted output agreed with full traversal under the current query. Refusals can be costly. Cache rows across fallback if valid for that provider. Apply external transport and resource bounds. No authenticity, wall-time or production integration claim.

## Replay

Python 3.13.12 from assigned Slot with X the Algebra Experiments directory. Assertions enabled. To replay the original v1.py run, put a copy named row_hint.py beside a copy of panel.py in an empty temporary directory outside the Slot pool and use that panel path. Compare output to wire.txt. The final verifier reuses those frozen frames.

    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier:$X/03-completions:$X/29-cert"
    python3.13 -B research/delta-algebra/test_row_hint.py -v
    python3.13 -B "$X/30-reader/follow.py" | diff - "$X/30-reader/follow.txt"

Guarded three-file MCP edit op 3115, explicit Slot sync, MCP digests matched. CLI compare verified all 101 prior overlay paths and modes preserved plus three additions. The configured check scoped to these three paths ran workspace Rust formatting only, passed, lockfile advisory. Three Python tests run separately passed. No Rust tests on this revision. An attempted slot status subcommand was unavailable. Confirmed mapping with slot path and sync. Usage after checkpoint reported one historical read/not_found and no new native failures. No CPU timing or paid job. Inference costs unknown. Next ask how close to minimal these schedules can be on binary histories.

Evidence manifest SHA-256 e8e2e097bfbf5296c7b5bce50cf68ed3d448ad17a02cb40968a8cd358579d2a4.
