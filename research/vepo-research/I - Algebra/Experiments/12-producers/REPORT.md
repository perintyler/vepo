# Unordered line packets can carry their own schedule proof

Vepo clean 2bb27f6. Algebra b9ef6cf7d8d498fe94fbd989735dfe4d4e57e935388a580602786e8a487c824d. Git d6036f206787580a4b0f6d8548b43e1579589ecf, Python 3.13.12. No Slot changes. The problem is to certify that *all* submitted jobs can be used once. No claim that the original authors could have guessed token identities or submitted these packets independently.

## Statement

A job reads named adjacent pairs in one or more files. Each file has an initial creator, permanent sentinels and unique immutable line identities. Each atomic replacement reads every pair along its old path between two retained neighbors. It consumes that path and produces a chain through globally fresh tokens between the same neighbors. Insertion between adjacent names and deletion of the entire interior are allowed. Context reads may overlap, consumed paths share no links. An empty change only reads. No identity reuse, external effects, failed acquisitions or lifecycle changes. Use file-qualified names and enforce creation first. Require structurally valid finite packets, including every consumed link in the read set.

Each production of a named pair, including initial creation, is a version. Assign each read incidence (one per job per named pair) to a producer of that pair. A version may have at most one consuming job. Require the producer strictly before each assigned reader, and every other assigned reader strictly before the consuming job, if any. Combine these constraints across files.

**Certificate theorem.** Acyclicity is necessary and sufficient for realizability of a complete assignment. Every topological order realizes that very assignment. In a topological prefix the live links are exactly the produced versions whose consumers have not executed. Thus all assigned pre-links are present at the next job. Named chains are contiguous by uniqueness of identities. The disjoint splices consume exactly their designated versions. New links containing fresh names cannot be live. A restored pair joins two endpoints that were separated by a nonempty removed interior. So fresh and restored outputs cannot duplicate existing pairs. This proves the invariant, including repeated names of pairs without ordering producers explicitly. The converse takes actual read versions. The independent Sol reviewer supplied the same argument and emphasized the geometric nonduplication step. A supplied assignment needs only indexing and DAG validation, linear expected work in packet incidences, vertices and emitted edges. The prototype additionally computes closure to infer missing assignments.

**Exact classes.** The fibers of this certificate are precisely the connected components under legal adjacent swaps. Linear extensions of the same DAG connect by swaps of incomparable events. Conversely a legal adjacent swap cannot move a link reader over a toggle of that link or interchange two toggles, since their enabling status would change. Other swaps preserve the assignment. The terminal set of links is initial plus the sum of produced minus consumed incidence vectors. Hence the final list of names and payloads is independent even across distinct feasible assignments. Selecting the specific original class is stronger than selecting any feasible order.

This is a specialization of ideas about [contextual net unfolding and read arcs](https://www.math.unipd.it/~baldan/Papers/Soft-copy-pdf/concur11.pdf). The application here uses the anchored geometry to infer valid line sequences from independently assigned versions.

## Why finding a certificate can be hard

Use [Guttmann and Maucher, Lemma 1](https://dl.ifip.org/db/conf/ifipTCS/ifipTCS2006/GuttmannM06.pdf). Intermezzo gives required ordered pairs and disjoint triples (a,b,c) with allowed orders abc or bca. Make one job per item, all on one file of private anchor pairs. Each inserts one permanent marker into its own gap. For a required pair, the later job reads the earlier marker adjacent to its left anchor. For each triple, b inserts a temporary marker into a separate gap, c removes it, and a checks the unoccupied gap. This imposes exactly the requested disjunction. No other dependency is introduced. There are at most two modifying splices per job, check-only reads allowed, and each pair has at most two versions. Existence is NP-complete since a candidate permutation is checked directly. The same script tested all 299 collections of up to three distinct required pairs on four items with one fixed triple. 7176 orders gave 336 valid, 149 instances infeasible. A two-triple test had 22 valid orders. All matched the certificate verifier.

Even with a supplied mutation order, p successive versions of a repeatedly broken and restored gap allow n labeled read-only observers to select any version independently, p^n classes. One needs at least ceil(n log₂ p) bits in the worst case to identify a requested class. This does not lower-bound the communication to find *any* solution. Either forbidding pure deletion or forbidding pure insertion eliminates repeated pair names under the fresh-token assumptions.

## Measured transfer

Process all singleton-owner incidences directly. Recurrent pairs retain producer domains. Add token creator before use and user before destruction where distinct. Remove impossible owners using known reachability (a forced intervening production or consumption also excludes the choice), unique consumption and assigned reader constraints. Iterate to a fixed point. A bounded search was prepared and unnecessary on this sample.

From the 249 first-parent transitions in 11-lines, extract anchored packet checks on 419 eligible paths. Keep 13 opaque paths separate. Randomly relabel jobs and shuffle their presentation with seed 1219. Hold out recorded read versions for comparison. This blinds the solver to chronological numbering but retains exact names, constant payloads and guards, which carry substantial information. The schedule constructor is a local program, separate from the test oracle in the same process. It did not receive the original order on eligible paths.

| Neighbor radius | Versions | Job-pair read incidences | Recurrent pairs | Initially ambiguous fields | Candidate checks | Residual choices |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 281244 | 116955 | 4 | 4 | 8 | 0 |
| 3 | 281244 | 167147 | 4 | 8 | 16 | 0 |

Two closure passes each. All inferred assignments matched the held-out original and one synthesized topological order per arm reproduced all eligible final bytes and read versions. Including serial order on opaque paths produced identical counts. Only four recurring pairs is a weak ambiguity test. The dominant explanation is that earlier token naming encoded dependencies. No new version-choice messages were required in this representation. There is no evidence of eliminated author communication, reduced latency, or viability without prior identity discovery. The independent small verifier tried 33774 permutations, with 182 valid orders and 154 valid assignments. Invalid packets exercised prereference, unknown names, missing adjacency and double consumption. Token cost unknown. Local replay deferred during high load and executed after recovery, with start and exit reported to Director.

## Replay

From the saved Slot, set PYTHONPATH to its research/delta-algebra directory. Run python3.13 -B with each of small.py, ordering.py and history.py in this experiment directory. Compare to corresponding text files. Keep the primary Git base and asserted code unchanged. Next ask whether all realizable orders mark exactly the same initial domain and final patch when initial files are unspecified.

Evidence manifest SHA-256 a179c9902d0360df03fa3e68768e9f6b305abc8a72881c757ddc0d7927ffb543.
