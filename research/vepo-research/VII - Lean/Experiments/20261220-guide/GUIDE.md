# Choosing the right Lean result

Run the commands from the private Slot root. Start with the observation the caller promises to preserve. A winner ID, a failure tag, a final Boolean verdict and a transcript can require different keys for the same history.

## Find and replay a proof

    python3.13 -B research/lean/library.py find movingWinner
    python3.13 -B research/lean/library.py plan Envelope.full Joint.reuse
    python3.13 -B research/lean/library.py check Envelope.full Joint.reuse

The lookup prints the source path and theorem line. Search accepts case-insensitive module and theorem substrings. Plan and check accept a full theorem name or an unambiguous suffix. The plan lists the transitive module imports once each in build order. The check copies that selection into a temporary directory, uses the pinned wrapper to compile fresh objects, then checks the axiom dependencies of **every named theorem in the selected modules**. For an alternate Lean 4.37.1 executable place `--lean /absolute/path/to/lean` before the subcommand.

Run `python3.13 -B research/lean/audit.py` to check the whole library. A successful partial build cannot rule out collisions between unrelated modules. The source index follows the declaration conventions in [README](README.md). It covers named theorems, excludes definitions, and uses the inventory in audit.py. All checks require Python 3.13 with assertions enabled. Use the same revision for all files.

## Which histories are interchangeable?

1. Start at `Envelope.full`. Old sources are visible IDs. The bound puts visible IDs and old comparison targets below a common fresh-name threshold. Unit rows give a zero self path and no zero path to any different label. Under these assumptions, matching the scored winner or absence on every old word of length at least two is necessary and sufficient for equality after every legal separated extension. Keep occurrence order, repetitions and the lexical order on labels. The raw comparison sums distances with repeats. Maximal reduction removes repeats in first-occurrence order and suppresses ancestors of other inputs.
2. The external observer sees IDs and absence. `Envelope.equivalence` explains how a fresh competing root exposes a cost difference. `Envelope.reachOfPure` recovers reachability by repetition under the unit-row condition. This argument requires the stated extension language. There is no assertion that the CLI can generate arbitrary fresh labels or arbitrary probe graphs.
3. For column deletion use `Envelope.project` and `Envelope.indispensable`. These preserve scored raw comparisons of arity at least two with all fresh and all needed old columns retained. Maximal reduction can still need a separate reachability index. Necessity of a column does not imply rigidity of all its entries. `Envelope.Tie.identical` and `Envelope.Tie.movingWinner` exhibit a winner at a lexical tie whose individual distances can move.
4. For finite optional-cost tables use `Envelope.Duel.Data.runLaw` and `Envelope.Duel.Data.runCertified`. The result is either none for substitution or a counterexample description. The supplied lists define the induced histories. To transfer a result to an external history check the coverage, validity and bounds in `Envelope.Duel.diagnoseLaw`. For the alternative convention of stopping at the first visible entry, use `Envelope.LiteralTest.Rays.Decide.runLaw` with a common target list. Keep these conventions separate on nonreflexive tables.

## Following a decision through the four programs

* **Algebra** gives the history signature through `Joint.historyKey` for a common visible interface and cutoff. A caller must show that its tests respect substitution. An arbitrary payload or a new observation of a hidden parent can invalidate that assumption.
* **Possibility** supplies the complete key for allowed conjunctions. `Shared.complete` compares passing unions. `Shared.tagged` retains the schedule and computes the key for the ready requests. A refused request carries its error. `Shared.extension` states the condition for adding a new observation under an externally fixed next status.
* **Foundations** asks which response rows are equal and how to encode them. `Joint.factor` requires both equal signatures and equal status schedules including refusal payloads. `Joint.minimalCode` characterizes exact tagged row equality. With a hidden baseline or one private change in the specific query model, `Envelope.JointCost.keyPrice` and `Envelope.JointCost.rowPrice` give the same optimal worst-case number of queries. This price is the ceiling of half the number of private labels mentioned by ready requests.
* **Computation** preserves ordered acquisitions. `Joint.reuse` transfers a cold-start hit plan given entry capacity, byte capacity and per-key size bounds, preserving the decoded trace for each fixed request. `Cache.earnings` preserves position rewards. `Cache.adaptive` preserves an adaptive interaction on supplied acquisitions assuming pointwise decoder correctness. None grants permission to skip acquisition. Check `Controls.failedHit` and `Controls.costMatters` before applying any cache result.

## Choosing a cost

| Question | Entry point | Important restriction |
|---|---|---|
| Which probes identify a conjunction profile? | `Shared.Profiles.Rect.adds` | Independent choices and least identifying families for the additive law |
| How many shared rational features decode the columns? | `Shared.Profiles.Rect.multiplies` | Product probes and least positive profiles |
| What if the output can fail? | `Shared.Schedule.taggedLaw` | All state and schedule combinations, one shared status per group, three outcome indicators |
| When does another group cost zero? | `Shared.Schedule.noCost` | Independent baseline masks. See `Shared.Schedule.obstruction` for duplicate masks |
| When is that test valid for every assignment of local tests? | `Shared.Schedule.universalPrice`, `Shared.Schedule.taggedBoundary`, `Shared.Schedule.emptyBoundary` | With constants in all old spaces and at least three states, require independent nonzero masks. In the tagged model exclude the automatically added constant from this test |
| What do masks and local ranks alone force? | `Shared.Schedule.taggedMinimum`, `Shared.Schedule.booleanMinimum` | Lower bound for valid realizations with dominating fields. Boolean attainment on a nonempty domain can change tests, preserving group order, masks, ranks and test counts |
| What does a degree cap force? | `Multilinear.Cut.exactPrice`, `Multilinear.Quadratic.universal` | Full cubes, rational multilinear degree. Boolean attainment proved through degree two |
| What coordinates certify an exact trace? | `Trace.universal` | At a legal anchor every Boolean-reply observer has a least certificate iff each value seen on any legal input can be installed on its own at that coordinate of the anchor |
| How many reachable traces require queries? | `Siblings.onePass`, `Siblings.exactCalls` | First disagreements, feasible walks and faithful recorded witnesses |
| How many lost replies can a fixed probe list handle? | `Envelope.Hyperedge.matching` | One visible whole-reply loss and a relational output on the private-label family |
| When do exact forecasts force the histogram? | `Occupancy.Batch.cutoff` | Uniform histories with replacement, known population and bounded ambiguity |
| Which pair costs become cuts after switching? | `CutModel.switchLaw` | The price tables and allowed file model enter the switchability test |

## Check the bridge to Vepo

    python3.13 -B research/lean/fixture.py
    python3.13 -B research/lean/joint_paths_control.py
    python3.13 -B research/lean/layout_control.py

These checks use disposable repositories. The first constructs two writes and a revert, then checks parent edges and output markers. The second compares the CLI answers to the model in `Shared.Replay.compare`. Its branch choices and literal grep verdicts come from Vepo. A separate wrapper injects refusals after successful reads. The third checks the optional-block string construction and grep results.

The comparison IDs in the joint harness are computed from stored edges. CLI results establish correspondence only on these inputs. The Lean proofs concern abstract observers, supplied coefficient domains, cost models and explicit input schedules. For dated release hashes, exact assumptions, falsifiers and the full saved revision, use the matching REPORT.md and EVIDENCE.sha256 under the private Lean Experiments directory. The two joint examples are in 20261219-jointcost and 20261220-jointpaths.
