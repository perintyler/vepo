# Change of representation with unknown contents

A schema is a finite list of (literal_length,) and (name, width0, width1).
A filling assigns independent tokens to each stored position, in order,
arm 0 then arm 1. A mask enables names simultaneously. The observation
is the entire output word for each mask, without cross-mask effects.
Assume at least two possible tokens. Write P ≤ Q when **every** filling
of P has a filling of Q with identical observations. This quantifies over
all software payloads in these layouts, with the same target filling
across all decisions. Different lengths can never agree.

## The transport theorem

For a common length function partition all pairs (mask, output index)
by the slot supplying that token. Then P ≤ Q iff each Q block lies
inside one P block. Sufficiency follows by copying that source slot.
Necessity follows by marking one conflicting P slot 1 and all others
0. Every slot is observed somewhere, hence the transport is unique.
One assignment of target values need only be checked against this
forced copy, and two successful transports compose to the direct one.
Transports form a thin category, with equivalence exactly isomorphism.
Concatenation respects the order since transports can be placed side
by side. Function then assumes the very same intermediate schema.
The low-level size check cannot establish this typing premise.

No mask table is required. Check total length, affine in the bits,
at the origin and by its slopes. Each target slot has a guard, either
true or one Boolean literal. At the all-off and all-on extremes every
slot appears at least once. Sweep visible intervals to locate the
unique proposed source of each target slot at one of these extremes.
The source must be visible throughout the target guard, and the two
affine positions must agree there. Once aligned at one point the
latter condition says exactly that every free slope agrees. Compare
whole runs at once. On failure flip the offending free bit to hide
the source or move it away from the target. Thus two adjacent masks
and a single marked source slot always witness nontransport at equal
length. This is stronger than the witness bound for comparing two
fixed fillings, where no fresh mark can be introduced.

## Generators and normal form

At slot resolution, guards with disjoint supports are exactly opposite
literals on the same name. They can commute. Mutual inclusion fixes
every slot guard and every coactive order. The two lists of slots
differ only by adjacent swaps of disjoint guards. Indeed move each
next required slot leftwards in turn. Each crossed slot must be
invisible whenever it is visible. Thus collecting each maximal
same-name run and summing the two arm widths, dropping empty stages
and summing neighboring unconditional lengths, is a complete invariant.
This is the partial commutation of [Diekert and Muscholl](https://www2.informatik.uni-stuttgart.de/fmi/ti/veroeffentlichungen/pdffiles/DiekertMuscholl2011.pdf)
for this independence relation. Fillings must be carried along by
the computed permutation. Bare normalization can change storage order.

For one-way inclusion add a generator splitting an unconditional slot
into complementary guards of one name. Copy its old token to both.
These laws are complete. A source block is partitioned by target
blocks. Each target occupies at least half the masks, so a guarded
source is unchanged, and an unconditional source is unchanged or
split exactly once. After these splits the partitions coincide, so
the previous commutation argument applies. In particular an upper
layout can be larger by at most a factor two in stored tokens.

## Conditional bounds

Each pair with a common upper has a least one, the **join**. Intersect
the slot partitions. In the presence of an upper, each nonempty
intersection is a disjoint union of blocks of that upper. It contains
at most one position per mask, so its support is a single literal or
the entire cube. These blocks admit an order by increasing sum of
the two source slot indices, since both indices increase weakly on
coactive positions and at least one increases strictly. This realizes
the join.

To compute it examine only unconditional slots of P. At an extreme
where one aligns with a guarded Q slot, every upper must split the
P slot by that name. When the Q slot is unconditional but prefix
slopes differ, the two positions can coincide on a literal half-cube
only if their difference involves just its one name. That split is
again forced. Reject incompatible requests. If there is no request,
the unconditional slots align everywhere. Sweep interval endpoints
to make all forced splits. Check Q ≤ candidate to reject remaining
impossibilities. P ≤ candidate holds by construction and every upper
refines every forced split. Two single-token choices on different
names have no common upper. Each would require preserving its own
guard on the same coordinate.

Each pair with a common lower has a greatest one, the **meet**. For
each guarded P slot mark whether the identical block exists in Q by
the same guard and slope test. Consider any common lower R. If a P
guard was already present in R, it must survive in Q. So each unmarked
guard arose from splitting an unconditional R slot. The two halves
lie in the same maximal P name run. If one half occurs identically
in Q, Q split that R slot in precisely the same way and the other
half is identical too. Thus the unmarked slots on the opposite arms
must pair by rank in that run, since splits preserve the order on
each arm. Replace those pairs by unconditional slots, interspersing
the remaining guards in the gaps. This yields the same result for
every R. More precisely this result is obtained from any R by splitting
exactly the unconditional slots split alike in both P and Q. Hence
it refines R and is a common lower. Reject unequal pair counts or
failure of candidate ≤ Q. Splitting each introduced slot recovers P.
A positive guard, literal, then negative guard of the same name and
the reversed order have no lower. The literal blocks force two
different diagonals across masks and inconsistent orders.

All operations on shapes use only binary widths. With s stages and k
names the two sweeps generate O(s) runs. The implementation uses
O(s(k+log(s+1))) dictionary, sort and integer operations with ordinary
hash table assumptions and O(s(k+1)) entries. No search over masks,
output expansion or arithmetic proportional to shifts. Applying the
copy schedule to concrete contents does produce the target storage.
For incomparable layouts an individual pair of fillings may still
agree. A missing bound is a statement about the permitted schemas.

## Controls and results

Guarded op 3247 from 71bbd4e5ed779d4c1750c272f8c1693ce3f40a083af0f1d4a04a4534788717d7 to 31c9d796a8e89c6198bd4ae3f69ee1fa38e7cbf7df4b0a9dec1f6bf99e7392a9, clean CLI/MCP 2bb27f6. Synced Slot 19, verified 188 retained paths and three added by byte, mode and addition digest. Scoped vepo check fmt only, lockfile advisory. Direct 144 tests passed. Use python3.13 -B -P with research/delta-algebra and 87 providers on PYTHONPATH, run both.py, large.py and reverse.py from the Slot. Saved outputs matched. Pilot oracle.py and panel.py predate the additional meet checks. test_first.py expected the wrong marked position in a swapped optional pair. The first aligned target position at both enabled comes from source slot zero. Fixed after initial.txt.

Fresh independent Sol refinement contributed the explicit partition characterization, coarsening obstruction and two minimal examples. One gap in its intersection argument assumed the position was fixed under the guard. Repaired above by considering any proposed upper. See refinement.md. The two extreme sweeps and compressed conditional bounds need no expansion of the abstract partitions.

* Exhaustive through two stages over the seven shapes of 87 plus all three-atom plans over one literal and four conditional unit atoms. Then 6,000 seed 907 pairs using 3,000 shapes and independent mutations, including splits and shuffles. 24,874 pairs in all. Matched explicit partition inclusion, equivalence, legal intersections and component acyclicity. 7,060 length-compatible pairs, 3,233 forward conversions with correct composition, 1,211 strict. All 3,827 other length-compatible comparisons separated by adjacent masks with the promised mark. 4,695 joins including 1,137 incomparable inputs. 4,472 meets including 914 incomparable inputs. 150 stages with 2^500-scale lengths took 76 transport spans.
* Git d6036f206787580a4b0f6d8548b43e1579589ecf, same 71 cases, 1,591 provider reads of 48,886,358 bytes. Cyclic and independent splits each mutually converted in all 71 cases. Single switch vs cyclic gave 40 equivalent and 31 without upper. On 81's byte proposals all 71 convert universally **from optimized layout back to original**, six also convert forward. For the concrete cases the reverse fills matched every time, 499 copy spans over 258,290 stored source and 270,755 target bytes. Exact verification with both private fillings available needs just that forced target comparison. By contrast the equality-only 89 provider consumed 136 probes emitting 919,306 bytes. These are different access assumptions. No claim that all private fillings admit the concrete savings. Telemetry 280 MCP calls, 11,854 CLI, one known absent read.
* Next test pairwise versus simultaneous compatibility across multiple independent contributors.

Evidence manifest SHA-256 d6450146c2da785da5b01be80a7605906d0e9dc8a58a8301396a4cc9102036e2.
