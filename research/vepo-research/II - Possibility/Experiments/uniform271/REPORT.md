# An exact connectivity predicate over 2^2902 rule choices

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Libraries A-D, Git controls, parser and receiver cut 3 as receiver269. Fix all path domains and declaration conflicts. Switch each eligible use record independently. A record is a spelling, path and LF row with its original donor mask. The family counts rule selections. Some selections have identical effects.

In A and D the solution graph under single-file changes is disconnected exactly when either of two conditions holds.

* The query_plan.rs insert key and any of the six opposite keys identified by cut270 on lib.rs are enabled.
* The vsym2.rs insert key and any of the 21 opposite keys on lib.rs are enabled.

The lists are disjoint. Hence (2^6 + 1)(2^21 + 1) of 2^29 settings on those keys give connectivity, independent of the remaining 2643 and 2873 keys respectively. In B and C all subsets are connected. Grouping records by name also worked directly. In A,D disconnection then requires insert and at least one of the eleven corresponding names.

### Certificate

Use cut270's complete list of minimal local separations as sufficient disconnection witnesses. Every mask avoiding them is contained in the complement of some minimal hitting set of those witnesses. This gives four downward boxes for each affected record model, two for each name model and one otherwise. On a box, fold a path value a into b if for each current neighbor value c the forbidden predicate for (b,c) implies the one for (a,c) throughout the box. A permanently forbidden source suffices. Otherwise the destination must be optional or allowed and every possible destination activator must also forbid the source. This follows by choosing singleton activators. The same test works on intervals after accounting for forced lower bits.

As in [dismantling](https://arxiv.org/pdf/1901.04398), a fold preserves solutions by a legal move or identity. The shared implication permits induction over all masks. All sixteen certificates ended at a singleton verified directly at maximum activation. D required 44662 neighbor tests and 2887 proposed folds across six certificates of 228 steps each. Discovery includes 10016646 bytes and the shared parser's 2374104 nodes. No enumeration over rule masks or byte maps.

Of 200 exhaustive tiny tests 135 certified, 58 contained disconnected cases, seven abstained despite universal connectivity. Sol's directed triangle in REVIEW.md gave a verified warning. The maximum alone folds, yet a relaxation adds an isolated point. Uniformity matters.

From Slot set E here and run bash "$E/replay.sh" with transfer139, midpoint174 and history118 caches in order. Stages run separately and wrapper syntax checked. Evidence 5cfa6c1a2ff27daa40e3e978e9d773a7f6b4b603decb013ddb06a8991d344109. Next seek a single reduced system preserving minimum joint edit capacity for every pair in every rule subset.
