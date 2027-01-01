# Exactly twelve files need revisiting at peak eight

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. I from 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf, all 9665 lexical observations and the local item-aligned chunk model of fallback288. Of the 151 changing paths, the following zero-based set suffices for repeated edits.

* vepo-cli, indices 12,17,28 for lease.rs, main.rs and strict.rs.
* vepo-mcp, 131,133 for lib.rs and shared.rs.
* vepo-project, 141,158,160,165,179,188,191 for compute/key.rs, live/mod.rs, live/queue.rs, mac_skeleton/private.rs, reconcile/candidate.rs, syntax.rs and vfs_engine/artifact.rs.

The identity of the set need not be unique. No schedule in this model using at most eight files per step can revisit fewer, even allowing reversals. This optimizes paths revisited, leaving open the number of writes. The route found uses 484 writes across 454 steps.

### Lower and upper certificates

Every path that changes only once has all its chunk switches equal at every boundary. Add those equalities to the sound unit consequences of closure287. An SCC spanning nine or more files forbids this choice. Using the projection of ties289, shrink each such set to a smaller obstruction by removing subsets while retaining failure. Apply the [implicit hitting set method](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) to the discovered obstructions. Branch on every member of a smallest uncovered set and memoize residual set systems. Eighteen obstructions in main.log, including six singletons, require a minimum hitting set of size twelve. Direct graph recomputation confirmed every obstruction. The master used 450 projected queries and 193 hitting states. A master solution alone would be only a lower bound, as Sol emphasized.

Collapse tied variables in the full original clauses and solve again. With the stated free paths this gives 501 switches, 980 clauses and 28 schedule attempts. The route lifted to the original switches with every affected clause checked, peak eight and twelve revisited files. All 250 tiny hitting problems matched exhaustive search. A disjoint pair fixture through twelve pairs needed twelve choices. See ties289 for the separate projection control. Candidate source bytes need not compile.

From Slot set E here and run bash "$E/replay.sh" with obligations11 cache. Stages run separately, wrapper syntax checked. Evidence 21e4c22c7aa0e2411f095a32f0797e8570538c00e78010a0d1b90f91f85864f0. Next approach the write lower bound of 163 at the same peak.
