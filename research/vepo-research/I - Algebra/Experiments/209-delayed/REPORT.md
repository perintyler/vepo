# The minimum cost of safe delayed approval

Keep CHANNELS except that each incoming label may come from any induced subideal of the sender's current jobs, independently. Decisions use just these labels and the receiver's own current projection. Require no false approval, and exact decisions when all labels are current. This permits waiting for evidence. The operation is addition only. A stale positive fact remains true. Compare the broader relationship between monotonicity and coordination in [Keeping CALM](https://arxiv.org/abs/1901.01930).

Optimize changes to static directed messages along one chosen topological trace. Correctness ranges over all ideals. Initial messages are free. Alphabet size is unrestricted. Count updates at the sender, independent of actual delivery or retries.

## Closure theorem

For each receiver R, use candidate events indexed by jobs outside R, each representing a transmission to R on completion of that job. For every remote cover p immediately below a job j of R build a constraint.

1. Start X at the strict down-set of j.
2. Whenever a sender's X projection contains p or a successor of p, fill that sender's projection to the shortest local prefix of the chosen trace containing the projection. Take global downward closure. Iterate to stability.
3. If R's projection now contains p or a successor, impose no constraint. Otherwise, for each affected sender, take its filled local prefix starting at the first member at or above p, inclusive. Require hitting the union of these segments with a transmission.

**Theorem.** The minimum number of changes equals the sum of minimum hitting set sizes over receivers.

For necessity X stays within the trace prefix strictly before j. Remove p and its entire upward closure from X to obtain Y. Where a constraint remains, R has the same state at X and Y. An unaffected sender has the same projection. If the constraint is missed, each affected sender's current label at X equals its label on the local prefix strictly before its first member at or above p. This latter prefix is contained in its Y projection and may be strictly smaller. These stale labels force the same approval at Y as at X, although p is missing.

For sufficiency a sender on a trace prefix reports the downward closure of its local prefix through its last chosen transmission, empty before the first. On any other local ideal it reports the downward closure of all its completed jobs. R takes the union of these facts with the downward closure of its own state, permitting a pending job if every cover predecessor is proved. Every stale fact is true.

At any ideal enabling j, start the construction for p inside that ideal. If a sender reached by the construction is off its trace prefix, its current message proves p immediately. Otherwise every filling and closure stays inside the ideal. At stability R either proves p locally or receives evidence from a chosen transmission. Thus current labels suffice. Along the measured trace every chosen transmission adds a previously unreported local job, so the count is exact. delayed.hit uses bounded exponential search with forced singletons and redundant supersets removed.

## Monotone labels

Restrict each channel to a label map monotone from sender ideals to some partial order. For each nonempty set C of a sender's cover predecessors of j, require hitting the local time interval from the last C member through the last of all sender prerequisites D of j. The per-channel minimum is interval stabbing.

If no label changes there, monotonicity forces the same label on all intermediate projections between the prefix just before the interval and the prefix through its end. Union the global trace before the last C member with the strict prerequisites of j, with or without that member. The two sender states are intermediate, and the receiver must distinguish them. Conversely select a point v in the interval. Certify C when C is complete and either v is complete or D is complete. This monotone predicate changes at v on the trace, is safe when stale, and suffices at every fresh legal insertion. The disjunction matters if v is unrelated to j.

There is a strict gap. In order p,c,u,r,q,j take p below c below u, r below q, and p and q below j. The owners are (0,1,0,0,1,2). The constraints give four changes without monotonicity and five with it.

## Results

Run python3.13 -B -m unittest test_delayed. Across 1,005 ownership and DAG combinations through four jobs, checked 43,692 stale combinations for both protocols. An independent oracle minimized changes on 2,455 receiver cases. It tried all change locations, distinguishing all unrelated off-trace projections and each separate constant run on the trace. This is the most informative encoding per change pattern. Tested whether any stale illegal state could mimic an all-current approval. All minimum prices agreed.

On d6036f206787580a4b0f6d8548b43e1579589ecf use the CHANNELS assignments and optimize for chronological insertion. Both delay-safe prices coincide here. Replay both protocols on the different RESIDUALS order and compare all pending decisions to direct prerequisites.

| teams | assignment | current only | safe minimum | direct cover | alternate general | alternate monotone |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 3 | 5 | 224 | 3 |
| 2 | random | 110 | 110 | 114 | 221 | 110 |
| 4 | bands | 11 | 12 | 15 | 601 | 12 |
| 4 | random | 189 | 195 | 202 | 617 | 196 |
| 8 | bands | 20 | 22 | 30 | 1,203 | 23 |
| 8 | random | 230 | 241 | 246 | 958 | 242 |
| 16 | bands | 37 | 44 | 55 | 2,082 | 46 |
| 16 | random | 259 | 264 | 266 | 1,372 | 264 |

The general construction is deliberately informative off trace and performs poorly when the schedule changes. This is a cost of that construction, without a lower bound on off-trace performance. The monotone design is preferable on this workload. No claim about network latency or payload size is implied.

Sat Dec 19 23:59:44 UTC 2026 parent ae2c174b8eedc2e80832d01f9bf5d7118c423081494a8eb366bf8a06df50d23a new 7ba1b181e3b208c61f8c443aa91e591b7e1046ce97bc536aedbd01751ae19cff op 3465. Clean CLI MCP 2bb27f6. Verified 550 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 568 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol delayed_review verified closure and stale prefix argument. Next characterize hardness and reduce off-trace cost.

Evidence manifest SHA-256 643794fac53588699bbbabb02ea5be6defe56cdacd839dea7fc0b1f2ec4cc485.
