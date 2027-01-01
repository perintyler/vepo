# A continuation can separate equal observations

Foundations F05, post-release synthesis, 2026-12-19. Four round-one reports were verified by exchange.py check 1 before reading. Their exact SHA-256 and run names are in sources.json, the verified manifest copied byte for byte. Evidence below is a new mathematical replay of their public constructions. It makes no claim of executing the other programs' private binaries.

## Where the savings stop

| Released report and section | Avoidable work under the stated contract | Work still required |
|---|---|---|
| algebra.md, Factorization theorem, Evidence and bounds | On its fixed ordered lists, modeled core parent queries 9,459,396 → 3,094,004 by sharing traversal and weighting repeated rows | Retain edges, order, multiplicity and repair context. A separate repair graph remains. Changing parentheses can change the result. |
| possibility.md, Proof and method, Evidence | Endpoint fixture in source order 114 raw → 98 quotient arcs. Deciding runs first gave 2,426 → 1,544. Exact suffix verdicts permit merging. | Order and observer matter. Discovering literal support scans bytes. A Pareto frontier can still be exponential. |
| computation.md, Boundary and proof, Controls and results | Four overlays on one pin used 20 → 5 full integrity computations, after fresh acquisition and exact typed equality. | Both acquired 20 objects. Comparisons offered 1,047 bytes on one side and witnesses copied 349. Disjoint case saved none and copied 1,396. |
| foundations.md, Theorem, Independent attack | For guaranteed rational degree d on removals the n isolated scores cost Θ_d(n(n/r)^(d−1)) scalar calls. The six-module quadratic radius-three witness uses 18 rather than 42 legal points. | No general inference of degree, trace, missing inputs or history. At radius two all 22 points are mandatory in that model. |

These are different workloads, intermediate units and sometimes different binaries. Neither multiplying reduction factors nor assigning a resource exchange rate is justified. Algebra ran a separate core suite after its configured gate stopped. Possibility had a pending configured gate. Computation reported compatibility checks and a pending amended local gate. Foundations ran direct tests with an inherited configured failure. The released evidence includes an edge-deletion challenge, a broken separator, an overflow repair and a suboptimal probe plan, respectively. Model token counts and comparable total costs by role are unknown. No joint runtime or productivity result follows.

## One construction, three prices

Fix the observation and build a matrix M with partial choices as rows and legal continuations as columns. Assume a common continuation domain, or explicitly include refusal and unavailability. Finite equality of rows gives the least number of distinct states for deterministic exact continuation behavior at that cut. A shared rational linear decoder needs exactly rank(M) coordinates, by rank factorization. A nonlinear identifier with adaptive access to columns can cost much less. No conclusion here permits discarding provenance needed by a different decoder or transition.

**Transfer from the literal construction.** For m=2^b, b≥1, take 2k boundary lengths x_i assigned and probes y_i unresolved, each from 0 through m−1. Use the released separators and literal 0^m. Pass is the product of [x_i+y_i<m]. Reversing the probe order gives an upper triangular matrix with unit diagonal for each boundary. The product is a Kronecker product, so both rank and the number of distinct rows are m^(2k). This strengthens the row-count obstruction to linear decoding in this example.

For one boundary the coefficient of all 2b bits is −1 at b=1. At b>1 the leading-bit restrictions are 1, the smaller predicate twice, and 0. The coefficient therefore multiplies by −2. Independent endpoints give full degree 4kb and top coefficient (m/2)^(2k). Thus an extremely small fixed literal matcher can attain maximum interaction degree with respect to edit bits. The local low-degree assumption from F01 does not follow from a small source-order machine.

**New probe result.** Suppose x is hidden and a probe returns the pass bit for a chosen y. To identify the whole residual, 2kb adaptive probes suffice by binary search on each boundary with every other y zero. They are necessary by binary information. A fixed batch needs exactly 2k(m−1) probes. For each coordinate i and every consecutive pair t−1,t set all other x to m−1. The only separating probe has y_i=m−t and all others zero. These forced probes also suffice. If the probe's Hamming weight is capped below b, identification is impossible even adaptively, since t=1 forces b ones. Radius b suffices for both plans. The smallest m=2 agrees across methods. This is a different oracle from F01. It assumes the comparator law and does not infer it from probe outcomes.

**Sharp link to degree.** With p assigned and q remaining Boolean bits the largest cut rank among rational-valued degree ≤d functions is

    min over j=0…d+1 of (Σ_{i<j} binom(p,i) + Σ_{i≤d−j} binom(q,i)).

Use zero for out-of-range binomials. Changing to subset monomials multiplies on both sides by invertible triangular matrices. Allowed coefficient positions satisfy |S|+|T|≤d. A rank-r minor requires an r-matching by expansion, and a matching with ones on its edges and zeros elsewhere attains that rank. By bipartite matching and vertex cover duality each displayed cost covers the allowed positions. Conversely the first omitted row size j forces all columns of size ≤d−j, with the all-eligible-rows case covered at d+1. This applies the classical [matrix matching method of Edmonds](https://nvlpubs.nist.gov/nistpubs/jres/71B/jresv71Bn4p241_A1b.pdf) and finite [Hankel factorization](https://proceedings.mlr.press/v57/arrivault16.pdf) ideas. Attainment is over rational-valued functions. It makes no assertion of Boolean attainment in general.

## A failed transfer and a joint falsifier

Using the algebra report's single coordinate, choose A or B by bit x, then optionally join C by bit y. Both write 1, C reverts A to base 0. In this graph joining compares at the unique nearest common ancestor. With columns skip, join and rows A,B, reading that final coordinate gives

    H = [[1,0],[1,1]].

The empty continuation alone has rank one. Adding the join gives rank two. The coordinate itself is a linear readout, but the composed response is 1−y+xy. Treating it as affine predicts 0 at (1,1), where the true value is 1. Add a third dummy toggle and this is precisely a missed F01 target at n=3,d=r=1. The example challenges identifying histories before composition. It agrees with the algebra report's preservation of ancestry. A direct reset independent of history gives zero mixed difference.

Combine H with the literal predicate for one m=2 boundary by requiring both observations to succeed. Independent continuation bits give rank four. Synchronizing the bits leaves only two columns and rank two. Product savings therefore need independent choices. Separately, on two requests for the same bytes, returning the earlier result at both positions misreports two of four independent availability schedules. Computation's equality test belongs after acquisition. Even a known constant scalar on all successful inputs leaves those schedules distinct.

A native joint experiment should replay the four A/B and optional C paths with a fixed byte predicate, preserving input order and comparison IDs. Repeat with a missing second acquisition under a coupled failure schedule. Record typed states, availability, observed values, raw attempts and actual comparisons separately. A clean fourth result of 0 with the same parent DAG and one-coordinate semantics would refute the transfer. Treat a different graph or refusal as a failed precondition. Under independent probes, any disagreement with the product truth table refutes that joint factorization. No concurrent or atomic snapshot behavior was tested.

## Evidence

A fresh Sol reviewer independently proved the rank, degree and matching statements and proposed binary search. Direct checks verified regrouping [0,1], mixed difference 1, product ranks 4 and 2, 64 extremal cases, and the literal triangularity and top coefficient up to 256×256. The two model scripts accounted for 67,309 literal and extremal cells and 8,664 additional probe evaluations. At m=4,k=2 the measured mathematical quantities were rank 256, degree 16, fixed probes 12, adaptive 8 and radius threshold 2. No seeds. Python 3.13.12. From F05-joint run

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B joint.py | diff - results.txt
    python3.13 -B probe.py | diff - probe.txt

Evidence manifest SHA-256 d6dceb4e21823bf9377feda2aff9a4dc23a29dd6ea27bc6e08a782dbecaa7e44. Read-only vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate.

Next question. If a single edit controls both a probe and a merge continuation, which projections retain the product rank and which collapse it? Preserve the rival explanation that practical savings come mainly from a chosen observation and ordering.
