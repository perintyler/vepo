# Minimum recovery libraries and static progress tags

At a stopping point a dispatcher knows which exact prefix finished. It sends one fixed-width tag to a worker that executes a single predetermined guarded continuation for that tag. The dispatcher does not run tests on tree contents and the worker has no out-of-band copy of the original. How many tags suffice to implement the same target partial function from every stopping point?

Use a flat exact target T on incomparable named roots with specified initial and final values, including absence. Each prefix P_i has the same initial tests on a subset S_i, makes exact assignments there and preserves the rest. Let D_i be the subset where P_i actually changes occupancy or value. Touched but unchanged includes reverted files. A continuation may use arbitrary guards, moves and helper paths in GUARDS.md.

## Exact reduction to subcubes

A family of prefixes admits one shared continuation exactly when the Boolean intervals

    D_i ⊆ K ⊆ S_i

have a common point K. For sufficiency install the target outputs, guarding roots of K by ANY and all others by the original initial tests including implicit vacancy. The tested roots in K are already known to have passed. This canonical continuation contains only constants and is executable.

For necessity, suppose prefix i changes a root which prefix j leaves untested. Start with valid inputs with no unrelated leaves. Replace that coordinate of j's poststate by its value after i. The continuation must succeed on this hybrid. Its canonical domain consists of independent slot tests and exclusions, and the hybrid uses only leaves admitted at each position in one of the two successful poststates. The hybrid is prefix-free even when one value is absent. Yet it is produced by j on an input failing the target guard. This contradicts exact failure behavior. Thus every changed root is tested by every member, and the union of all D_i works as K.

Pairwise compatibility therefore suffices. Connect conflicting pairs by an edge. The smallest library is exactly the chromatic number, so the minimum fixed-width tag has ceil(log₂ χ) bits for a nonempty family. Every simple graph occurs. Give each edge a coordinate initially absent, untested at one endpoint, tested and changed at the other, tested and kept absent elsewhere. Each such box is an executable prefix. This realizes the [subcube and biclique-cover correspondence studied by Pinto](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v21i1p19) in a tree-repair setting. General minimum grouping therefore includes arbitrary graph coloring.

## Nested tests give a certificate of optimality

Order prefixes by inclusion of S_i, breaking ties arbitrarily. For each i take the ordinary integer interval [l_i,i] where l_i is the first index whose tested set contains D_i. Compute the left endpoint from first test times of the changed addresses. For i<j the intervals meet exactly when D_j is contained in S_i. The other inclusion condition is automatic. A common integer t supplies the mask S_t.

Scan by right endpoints and select the current right endpoint precisely when the latest selection misses the new interval. Dispatch each case to the latest selected point. The selecting intervals are disjoint, so those stopping points are pairwise incompatible. They certify that even arbitrary noncontiguous groups cannot reduce the library size. Returned tags can be checked by recomposition, with witnesses verified by pairwise conflicts.

## Evidence

Run python3.13 -B -m unittest test_library. UNIFORM.md agreed on 3,654 three-case families over three keys. Exhaustive set cover over all masks agreed on 1,024 nested chains. The edge construction represented all 1,099 labeled simple graphs through five vertices.

On 249 chronological first-parent jobs at d6036f206787580a4b0f6d8548b43e1579589ecf the tested sets of cumulative prefixes are nested. Each window gets a separate library. Bits below are maxima over windows.

| window | cases | minimum total continuations | pair conflicts checked among witnesses | raw bits | optimum bits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 281 | 229 | 743 | 4 | 4 |
| 32 | 257 | 159 | 1,526 | 6 | 5 |
| 249 | 250 | 93 | 4,278 | 8 | 7 |

This certifies the counts from UNIFORM.md without its contiguity restriction. The simple full-root continuations here use 40,176 root entries at full width, versus 31,585 for the more selective shared repairs constructed there. Minimize storage separately. These bounds concern static progress messages. Conditional code inspecting the poststate, embedded metadata, direct access to the initial snapshot or exposing intermediate diagnostics changes the problem.

Sat Dec 19 21:45:09 UTC 2026 parent 607ef1ad4be20e8fc7e7aa8299e785c033530cc3a381f6657cb8769e74d41c20 new ce3735680a4c5b9d11c8a869c6fb5473a8122d451dbabb64958ee87a6490f8dd op 3399. Clean CLI MCP 2bb27f6. Verified 439 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 457 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol library_review confirmed subcube representation and static tags. Next arbitrary order ideals of jobs.

Evidence manifest SHA-256 b6a3c56ea1028bc48ab7ff5971bb891d24f79769ddb966be8a7ec2ad7a99a463.
