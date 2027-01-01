# A path cut for keeping a timing bound

Fix WRITER's directed register model and strongest static start vector L. Keep validity on every concrete route. When can a smaller assignment reproduce all abstract starts? This concerns the precision of [abstract execution](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml) as well as order representation.

For each job b with L(b)>0, **one** channel read by b must have the following property. Its writers a with score L(a)+duration(a) ≥ L(b) meet every source-to-tail(b) path. This condition is necessary and sufficient.

Treating scores as fixed, a channel's value at a vertex is the minimum over incoming paths of the maximum score of its writers on each path, with empty maximum zero. Max with a fixed score distributes over min. If earlier starts are correct these are exactly the computed channel values. The maximum across inputs reaches a positive target iff some one channel reaches it. Apply this argument inductively. No valid assignment can exceed L. Different paths may supply different writers but the chosen channel must work on all of them. Sol cut256_review confirmed this condition and supplied a two-branch example with private readers.

For fixed reader sets add as writers all earlier jobs compatible with every reader of the channel. Each addition is safe and can only raise values. This maximizes precision given those reader sets. Recompute compatibility when adding a reader, since previously valid writers may become forbidden. Recheck all covers.

## Exponential separation in a layered family

For k positions take one initial branch per nonempty subset S of [k]. Each has k independent producers in fixed route order. Position i takes time |S| if i belongs to S and k otherwise. After joining through empty zero-time connectors, run independent readers b_T in fixed order for all nonempty T. Each depends exactly on the positions in T. Give each incidence (i,T) a distinct file, used by position i on every branch and by b_T. Bit toggles give identical snapshots at the join. Durations are supplied independently.

Order alone costs k channels. One per position works and singleton readers force distinct channels. The strongest start of b_T is |T|. Every branch supplies a producer in T with duration at least |T|, and branch T attains equality. A channel serving both b_T and b_U can receive only positions in their intersection. Earlier readers and connectors are incomparable with the target readers. If the intersection is empty the channel supplies zero. Otherwise on the branch indexed by that intersection it supplies at most its cardinality, strictly below the larger of the two targets for distinct sets. Thus one channel cannot witness both path cuts. The exact combined cost is 2^k−1, achieved by one channel per reader. The example has exponentially many readers. This establishes no universal upper bound in k.

## Evidence

Run python3.13 -B -m unittest test_pathfloor. Among 133,120 valid two-channel assignments on the small three-arc family the test always passed and agreed with replay. This control has no timing failure. A second fork with three channels has 205 valid assignments, 36 failing the timing requirement. The criterion agreed with all of them. Layered cases through k=6 checked all pair obstructions and both feasible constructions. At k=6 there are 63 readers, 504 jobs and 12,096 possible covers.

At d6036f206787580a4b0f6d8548b43e1579589ecf the minimum 14-channel coloring from WRITER missed 35 of 525 positive cuts, with 340 understated starts. Expanding writers left one cut failure at edge (196,218), with 266 understated starts including the failed job. Adding this reader to channel 3 fixed the cuts but broke four required covers. Adding it instead to zero-based channel 5 and recomputing safe writers passed all covers, prohibitions and cuts. Full abstract replay matched the strongest vector at all 575 jobs and gave height bound 4,737. These 14 channels use 4,447 reader and writer incidences versus 127,553 in the per-reader construction. This minimizes channel count by the existing clique lower bound. Incidence optimality remains open.

Next determine whether any bound in k survives beyond layers when different routes use different intermediate jobs.

Sun Dec 20 02:44:20 UTC 2026 parent 42f30a1b255ae6c0463bbd508b88c049c2e3a742fac58f4628d58635719eade2 new c6e2a7f9efbe5aae9158ea021f06ddfbcfd59c3d89894dc5221fec47adaf39dd op 3540. Clean CLI MCP 2bb27f6. Verified 691 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 716 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol cut256_review verified the path criterion and provided the private reader fork. Next classify the fixed-alphabet boundary.

Evidence manifest SHA-256 81ef71956e9651ad5c6ddfbd02c55ad7e2e63818513266d36cccfe300e4280c7.
