# Independent choice is a vertex separator problem

Two developers may each report a valid local state at the same public checkpoint. Can we combine those choices without any cross-check? Require **every** combination of individually reachable private labels within a public value to be a valid global report. This strengthens BROADCAST, which only assumes valid inputs. As in [world-set decompositions](https://arxiv.org/abs/0705.4442), a Cartesian factorization replaces global choices by smaller independent choices. Here we also require exact union across public values, and derive the factors directly from job prerequisites.

## A canonical graph

Let P be a finite job order. The public value is projection of a completed ideal onto an arbitrary subset A. Other labels have fixed capacities, and union uses just public and own labels from both inputs.

**Rigidity.** Delete A from the undirected Hasse graph of P. The connected components are the finest possible private blocks. Every successful codec assigns each component intact to a worker, whose labels in each public fiber are a bijective relabelling of its projected jobs. Conversely, every assignment of components works if each worker's projection in each fiber fits its capacity.

Proof. By BROADCAST there is a fixed partition of the private jobs whose parts are determined by the corresponding workers and public value. Within a fiber the number of ideals equals the product of reachable label counts by exact storage and independent choice. Each projection count is at most its label count. Their product is at least the number of ideals by injectivity. Thus every inequality is equality, giving bijections and all combinations of projections.

Suppose a private cover p < q crosses workers. The principal down-set of q and that set with p and q removed are ideals with the same public value, since nothing lies strictly between p and q. Taking q present and p absent is an impossible combination. This proves necessity.

Conversely each cover implication between private jobs is internal to one component. Each remaining cover has at least one public endpoint. Recombining projections from the same public fiber therefore preserves every cover implication, hence the ideal property. Union is local by BROADCAST. Compute covers before deleting public vertices. In a chain of three with the middle public, the endpoints can be separated even though they remain comparable. In a diamond, publishing just one middle vertex leaves the other path.

## Making all private choices valid at minimum word length

Use the chain compression model of PREFIXES with fixed off-chain colors. In a gap all skipped chain members must have one color because they are comparable and simultaneously free. Assign all to either side. For each assignment compute projected ideal counts x and y and test that their product equals the number of ideals of the free suborder. The test is exact by the injection into the product. Reject over-capacity sides. Restrictions to shorter gaps preserve feasibility by fixing more public chain values and deleting those fixed members from the private parts. Hence the first infeasible gap ends the scan from that start.

With W word bits and at most H public bits, each gap costs the maximum of its rounded product and 2^(W−H). This reserves padding to cap the prefix length. Minimize total cost by shortest path and place the aligned prefix blocks by decreasing size. Unused padding is zero. Independence covers reachable labels, excluding unused binary codes.

## Results

Run python3.13 -B -m unittest test_separators. Enumerated 254,253 assignments to public, left and right for 1,099 forward-edge orders through five jobs. Exactly 113,069 allowed independent choice by explicit projection. Hasse components agreed throughout. Compared padded path optima with exhaustive subchain and coloring alternatives preserving the chosen off-chain assignment.

At d6036f206787580a4b0f6d8548b43e1579589ecf fix the full-chain coloring from PREFIXES. With 20 total bits, shared limits of four, five and six bits need minimum padded volumes 2,228,224, 1,343,488 and 950,272 respectively. Each pass examined 1,110 gaps. Six works. The selected 33 checkpoints separate 33 private components. There are seven four-bit, three five-bit and 24 six-bit public prefixes. Each worker uses at most eight private bits. Checked all 710,848 combinations of reachable private labels for packing and decoding. Their counts equal the full ideal count and the graph certificate guarantees validity. Verified 2,000 seeded exact round trips and merges. This removes the 5,824 incompatible pairs of the 195 compact layout.

These are independent choices of down-sets of the fixed job graph. They do not justify arbitrary new edits or guarantee execution success outside that model. Six is minimal for this subchain and fixed off-chain assignment search. An all-chain relaxation pricing just rounded full window counts gave 851,968 for four shared bits. It cannot exclude four globally.

Sat Dec 19 23:17:58 UTC 2026 parent 590af97c84e2fc91b2d7e1b2b21b6ce6d37f00a254a965e31182ea1b2c467a08 new 83945bea582da3cab3e2b87c87cf212a863c8fef607d7d9097244fd30dbe89b9 op 3440. Clean CLI MCP 2bb27f6. Verified 511 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 529 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol separators_review independently proved rigidity using product covers. Next generalize to arbitrary public congruences.

Evidence manifest SHA-256 9e7e3c9341aaac5255e96ee3465431b0ff8ed02f17c88af08fc9a6637c8256b1.
