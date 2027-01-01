# Per-root reuse has discrete price drops

Let D(k) be the minimum number of whole-source anchors such that every possible query source matches an anchor on all except at most k transitive roots. Different roots may use different anchors. The match concerns **exact recorded trace values** under reach79. Sampling a few executions cannot establish these bounds. Neither expected runtime nor successful execution follows.

|Policy|k values inclusive|Exact D(k)|
|---|---|---:|
|Unique|0|80640|
|Unique|1–6|84|
|Unique|7|56|
|Unique|10–40|28|
|Unique|52–59|14|
|Unique|94–333|2|
|Unique|384–2628|1|
|Broad|0–1|116121600|
|Broad|2–5|7257600|
|Broad|6–13|3628800|
|Broad|14–16|1814400|
|Broad|17–18|1451520|
|Broad|19–20|967680|
|Broad|69–2333|120960|
|Broad|2342–2831|1|

Other thresholds remain bounded in check.txt. The intervals there run until the next listed breakpoint. Exact for 2532 of 2629 unique thresholds and 2776 of 2832 broad. The long plateaus dominate these fractions. At the 90% thresholds (262 and 283) allowing per-root mixing gives no improvement over requiring one common anchor per source. At zero misses the common-anchor requirement costs 390168576 and 76082872320 respectively, since observing every name as a root recovers the entire eligible bag vector, whose per-file class counts multiply.

## Certificates

Every root's exact trace partition refines its mandatory projection and is coarser than its possible projection as in reach79. Suppose more than k mandatory projections refine product partition P. Omitting any P cell from the dictionary then forces every root in that group to miss for every query in that cell. This proves the lower bounds. In particular 334 unique and 2334 broad mandatory projections refine their respective cohorts82 partition.

For upper bounds select a primary P and one point per cell. Fully cover as many possible root partitions as certified by the following lift. Each secondary has at most one file whose partition is not coarser than P. For a given exceptional file, choose local representatives hitting all requested classes, minimizing the largest number in any P block by branching on an unhit class. Choose digits ignored by all secondaries exceptional there with product capacity at least that maximum. Use their mixed-radix value modulo the number of representatives within each chosen P block, taking an arbitrary member when no representative is needed. Any requested cell can now be hit by choosing contained P blocks on regular coordinates, the block of a chosen representative at the exception, and digits giving that representative. The digits can differ by exceptional file. Other output choices remain within their P blocks. A separate verifier checks all claims in proof1.json and proof10000.json. For the 84 and 56 cases explicit rows additionally cover multi-coordinate exceptions. All required projections verified directly. Lower and upper bounds are unconditional within this discrete model.

Sol dictionary83 observed that missing roots need not be fixed across query sources. A fixed ignored set yields only an upper bound. Compare [partial covering arrays](https://arxiv.org/abs/1605.02131). Here coverage is measured on each individual possible query and partitions depend on the file observer. Seed 8301, 186 of 200 tiny candidate lifts certified and verified row by row. No conclusion from unsuccessful lift search.

Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Private 47650ffd9df5d5892f7174117123b3fcc514c5cfbd9752b462e9d043ec575ddb. Same original product b86fc4720e1e573b607214f972d8aaae862d50c67921450d9caeda7454c122bf. CPython 3.13.12. Evidence 97ac600ef32f46bae11a8a3c886e0e606462dee2f4b07464fbd6a2a5528cc797 and reach79 3ccc9b4215be82d1cb136d7141e0ada7e9d5e79f1fca45ccaa3fff9a31de26c7. Run bash "$E/replay.sh" from Slot with E naming dictionary83 and optional obligations11 cache. Stages exercised, wrapper syntax checked.

Next seek an exact per-query bound from structure shared by most roots and determine when per-source exceptions materially improve performance over ignoring fixed roots.
