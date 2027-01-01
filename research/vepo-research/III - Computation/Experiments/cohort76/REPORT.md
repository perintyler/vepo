# Exact shared state across independently answered branches

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Use the 32 distinct 12-position bases extracted from verified forks75 payload1 and its compiled diagnostic. Hypothetical future edits only. Every event toggles a known subset of positions across the branches. All finite sequences allowed. Fixed bases and setup, current answers on demand, no source reread. Every named output must be correct separately. The mutable state count excludes event validation, immutable code and bases, propagation of full reports, provenance and acquisition. A rank minimum is not a CPU-work minimum.

## Reachability and minimality

Let W be the binary span of allowed event vectors. For branch i let Uᵢ be its projection of W, bᵢ its fixed starting bits and fᵢ its observer. Compute Kᵢ, the translations in Uᵢ preserving fᵢ on the entire affine slice bᵢ+Uᵢ. Form the simultaneous linear map from W to the direct sum of Uᵢ/Kᵢ. Its rank r is the exact number of mutable bits required.

Indeed projected cosets update by addition and suffice for reporting. If two endpoints map differently, pick one differing coordinate. Their difference there fails the stabilizer test at some point in the slice. A common event sequence can move the first endpoint's projection to that point by definition of Uᵢ. No requirement on the other coordinates obstructs that continuation. Thus distinct images need different states by [Moore distinguishability](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf), even for history-dependent machines. This extends toggle73 to a restricted edit space. Sol independently derived the affine-slice version. The single-coordinate lift is a Lean candidate.

## Results and limitation

The full local stabilizer of the compiled c8 label is trivial. Every nonzero translation changes some answer. Each of four schedules reaches every assignment on every branch. The sum of separately optimal local state widths is 384 bits.

| Allowed masks by branch for each byte position | Exact bits |
| --- | ---: |
| All branches together | 12 |
| Four separate groups of eight | 48 |
| Every neighboring pair on a cycle | 372 |
| Each branch independently | 384 |

For the cycle the generated masks have even parity on each of twelve positions, and summing along paths generates every pair. This loses only twelve dimensions. The shared schedule achieves a factor of 32 in mutable state but still owes 32 independent answers.

One new authority can invalidate previously discarded information when projections are restricted. In 31 recorded bases the final y bit is zero and the weighted score at least five. Independently toggling that bit preserves the issue on each branch. The joint state cost is zero. Add one fixed event that translates every initial base to the pattern with just the first two x bits set. In that slice the score without the private bit is four, so each private bit independently chooses the issue. Cost rises to 32 bits, including which slice is active. Sol also gives an abstract unbounded example and two fully surjective coupled observers with every joint answer attainable but half the additive cost. Once all local domains are full, adding one generator can raise rank by at most one.

## Implementation costs and replay

The script reduces local periods then encodes global event increments by binary row elimination. Update by XOR with the encoded increment and reconstruct the joint representative for a report. Compared every tested output tuple to direct masks and independent evaluation of the compiled family. The six scenarios each use the generators in order, reversed, then 1000 seeded random events. Also checked 120 small generated systems against the entire joint stabilizer and all event subsets. Each of two identical passes used 22408 updates including synthetic trials, 22340 period comparisons and 3133 elimination XORs.

Static cost can dominate. For the shared run the dense transition and decoder capacities are 144 and 4608 bits and report reconstruction used 6288 whole-vector XORs. For independent updates the corresponding numbers are 147456, 147456 and 304048. Static numbers exclude Python storage and metadata. A direct mask array avoids expensive decoding. Running this construction for general arbitrary observers can require exponential orbit enumeration. No measured universal computational speedup. Next address the cost of producing separate answers from a compressed state.

Use Python 3.13.12 with frozen forks75 adjacent. Run python3.13 -B test.py and compare with first.txt. No native calls. Neither prior fixture setup nor label compilation is included in these offline counters.
Evidence manifest SHA-256 05625ad924e9400a80bad1e1193493aa61e81bada8138418b623d4d9b4113f08.
