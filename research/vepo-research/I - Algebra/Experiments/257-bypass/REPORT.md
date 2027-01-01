# A sharp boundary at three physical files

Keep WRITER's static directed registers and the PATHFLOOR precision criterion. We want to preserve every route order and simultaneously attain every strongest abstract start L under pointwise minima at joins. This observer combines exact per-route semantics with a specified [abstract interpretation](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml). Its optimum is a statement about the representation. The strongest abstract starts can still be strictly below true earliest times.

**Two files always need at most three channels, and three can be necessary. With three files there is no finite bound, even when the order alone needs exactly two channels, every nonempty job touches at most two files, and all routes are equivalent guarded transactions.**

## Two files

Keep the two original read-write channels. Add one written by every nonempty job and read by every joint job. Its added edges are safe. Joint readers attain their strongest bound because every nonempty predecessor can write to their register. Empty jobs have zero start.

For a singleton x reader b of positive start consider a prefix lacking an x-touching job of score L(a)+duration(a) ≥ L(b). By PATHFLOOR a safe high writer for b must exist there. A y-only job can reach b only through a joint job. Take the last joint job h before b. No later job in this prefix can supply the required score to b. The same holds when appending this suffix beginning at h to any prefix reaching h. Since h itself has insufficient score, every prefix into h must already have a high nonempty writer. All such writers are safe for h. Thus L(h) ≥ L(b), a contradiction by nonnegative duration. The x channel therefore passes the required cut. Exchange x and y for the other case. Sol twofiles257_review confirmed the argument.

For sharpness choose a pair of duration-two toggles on x or a pair on y, then join. Run a duration-one x job, a duration-one y job, and a joint reader. The two singleton tests have zero strongest starts. Their respective incoming covers require distinct channels because each test must remain independent of the opposite branch. To attain joint start four one channel must receive both final toggles, impossible for either test channel. Three suffice by the theorem.

## Three files and bypasses

Each named block toggles its footprint twice, returning the snapshot to empty. Use A_i on x, H_i and H_ij on z, D_i on x,y, and B_i on y,z. Each toggle costs two units in A and H and one in D and B. For n indices the only routes, ignoring empty connectors, are

* A_i D_i B_i,
* H_i D_i B_i,
* A_i H_ij B_j for i different from j.

Share A_i before its outgoing choice, D_i after its input join and B_i after its input join. A zero-time empty connector on the first route keeps the two choices distinct. Every route touches all three files and restores their absence. Under exact old-value checks this requires vacancy at x,y,z including shape, passes unrelated input through, and has identical behavior before arbitrary future tree transactions. It does not preserve audit observations. Timings are supplied independently of physical index operation counts.

Two channels realize the order. A and D read and write the first. H and B read and write the second, with D also writing the second. One cannot suffice because H_i and D_i have internal covers but must remain mutually incomparable.

On the H_i alternative the first D_i job starts at zero, so abstract D_i finishes are at most one and two. The first B_i job has strongest start four. The last toggles of A_i and H_i and all incoming H_ji are safe for that B_i and cover all routes into it. A score over four cannot pass the cut through D_i. Thus the witnessing channel for B_i must include the last toggle of A_i, the only sufficiently high writer on that prefix. It must also include the last toggle of H_i. It cannot serve any other B_j since A_i is independent of B_j on the bypass. Sol constant257_review confirmed this n-channel obstruction.

One additional channel is necessary. The cover from the last A_i to the first D_i cannot use another index's channel, which excludes A_i. Its own index's channel contains H_i, forbidden for D_i. Conversely use one shared channel read and written by A and D. Use one channel per index i read and written by H blocks leading to B_i and by B_i, and also written by A_i and D_i. On each route these channels introduce only true dependencies and supply the high cuts. Direct recurrence gives starts (0,2) in A and H, (0,1) in D and (4,5) in B. Hence the exact price is n+1.

## Evidence

Run python3.13 -B -m unittest test_bypass. The two-file compiler matched the strongest pass on 4,164 exhaustive tiny masks and 1,500 seeded larger DAGs. The third channel improved some bound on 543. On the sharp fork, exhaustive enumeration of 8,256 unordered pairs of reader sets with maximally compatible writers left 128 order-valid pairs and none meeting the precision test.

Checked the bypass assignments, prohibited comparisons and scores through n=24, giving 1,320 jobs there. The typed guard panel initially ran 1,140 routes, exceeding my intended 1,000-route limit by 140 because I failed to sum the fixture sizes. Preserved that pass and added a pre-dispatch size check. The bounded panel omits n=12 and verifies all 984 remaining routes, with one identical compiled plan. No native speedup is claimed.

Next test how often this obstruction appears in small projections of a real history, and whether conditioning on the selected outgoing branch removes it.

Sun Dec 20 02:48:06 UTC 2026 parent c6e2a7f9efbe5aae9158ea021f06ddfbcfd59c3d89894dc5221fec47adaf39dd new 54147e8a02521435600432ccf7d2b033001c08acb0422c3f81f9b146b8483586 op 3543. Clean CLI MCP 2bb27f6. Verified 694 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 719 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol constant257_review and twofiles257_review confirmed the constructions. The initial semantic run exceeded the self-selected route allowance by 140. The guarded replay checks 984. Next use backwards propagation of subset demands.

Evidence manifest SHA-256 0404c9a63ddf9d58ad802149db602a93e0133c26372804575c88bd15e747b13e.
