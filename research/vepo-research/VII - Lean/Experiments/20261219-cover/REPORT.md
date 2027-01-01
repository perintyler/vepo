# Exact discovery of unordered trace cells

19 December 2026. Verified Round 15 Computation, Deterministic unordered control, ordered comparison and necessity argument. computation.md SHA-256 68e88a463bbb49737e7b35d68ec70a77758cefb88c7c15aa54fce0370140eccd, manifest 92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf.

## What survives

A deterministic scheduler can query each cell exactly once without knowing the number of cells, seeing the test order or bounding the number of literals in advance. A reply must give the whole cell of its key as a binary subcube. Labels must be stable on cells for lookup. The matching lower bound holds for arbitrary independent Boolean labels when a reply depends on labels only through the current cell. It holds on every assignment for any deterministic algorithm correct on every assignment. A known constant observer or a reply carrying labels of other cells escapes that argument.

There are different requirements for finding an uncovered point and for stopping. Summing report volumes below the size of the space always supplies a missing point, even with overlap. With equal totals a hole costs exactly one unit of excess coverage elsewhere. Thus at equality, coverage is equivalent to no overcount. The stopping equivalence holds on every restricted binary prefix including leaves iff there is no overcount at any point. At a single root where totals differ this last necessity would be too strong.

On promised domains choose the branch maximizing remaining capacity minus usage. Simply minimizing usage can fail even for disjoint cubes. Take the legal words 000, 100, 101, 110 and singleton reports for the first three. The zero branch with fewer reported points is full. Descending by deficit finds 110. This correction requires access to the true restricted capacities and loads. For indexed choices capacity can count the occurrences of each output. Distinct-output coverage and occurrence coverage then agree if all occurrences of a word have the same membership. Computing those capacities efficiently is a separate problem.

## Machine-checked map

All modules use namespace Atlas. Volume.total sums natural capacities recursively over binary points. balance, atEquality and sound relate holes, excess, exact stopping and Clean. descend proves the search for arbitrary integer counts ≥0. GreedyCube.everyPrefix proves necessity and sufficiency via singleton prefixes. AtlasFailure.misleading proves the unequal-capacity example. overlap checks that 0* and *0 have total four and miss 11.

CubeMass represents each coordinate by an optional fixed bit. exactMass and volume prove that summing 2^(n−r) for r literals counts every matching point with multiplicity. GreedyCube.pruneLaw restricts reports to a branch and drops that coordinate. greedyLaw proves that comparing the two surviving volumes implements capacity search on the full domain. fresh and absent yield an explicit new input whenever the sum is short. stop justifies termination under pointwise disjointness.

Carry and TokenOrder work in Atlas.Tokens. carry establishes strict ordering, preservation of the represented integer and the exact identity collisions plus final token count equals input token count. compareLaw proves lexicographic comparison after reversing the sorted list. sameSearch transfers the greedy result to the sparse comparison code. The exponents count remaining free bits, with a common scale within each branch comparison. The scan still tests equality against total volume using ordinary naturals. The proof counts collisions only. It supplies no bound on insertion scans, allocation, bit complexity or execution time.

AtlasOracle.scan is an actual Trace.Observer querying a vector and receiving a cube and payload. logBook equates its receipt log to the list of replies at its reads. Exact is the full-fiber condition. AtlasScan.schedule maintains distinct visited keys and a remaining fuel bound by the missing mass. explore uses a priori 2^n fuel, never querying after full coverage. once gives all keys exactly once. exactCalls relates the read count to any distinct listing of reachable keys. lookup recovers the label of every input from any matching log entry. AtlasTrace.traceExact instantiates this with the earlier Trace.product proof. On each Boolean coordinate the opposite bit is either permitted by every test on the anchor path or excluded, even with repeated adaptive tests. The resulting receipt model is noncomputable. traceScan demonstrates discovery for such observers. lower uses Trace.replay to flip an unqueried label while preserving the whole adaptive run. It works for arbitrary query types and will apply to constrained ordered traces as well.

## Controls and limits

A fresh Sol derived the deficit invariant and unequal-capacity example independently. A separate Sol audited the statement types including locality, receipt model and counterexamples. Costs unknown. [Filmus et al. on hitting formulas](https://drops.dagstuhl.de/storage/00lipics/lipics-vol287-itcs2024/LIPIcs.ITCS.2024.48/LIPIcs.ITCS.2024.48.pdf) use clauses whose falsifying assignments are disjoint. Here the disjoint cubes arrive adaptively. The proofs join volume-guided discovery with the earlier trace model and separate the general deficit rule from the stronger hypothesis for exact termination.

atlas_control.py enumerated all 165 partitions through three bits and made 794 calls for their 794 cells. It also replayed the five-cell unordered example directly. Of 4,304 report multisets through three bits with ≤3 reports, 2,748 were below capacity and all yielded valid witnesses. Another 520 reached exact mass with a hole. An additional 20,736 capacity and usage pairs passed balance and deficit checks. The released randomized acceleration and expected resource bounds remain unproved here. This abstract oracle requires reliable successful replies. No inference about failures, native disjointness or actual resource consumption follows. No native oracle assumed.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3168 from 59a605565cc47dd200fe5b7690116676c5ba6b81daa8c4da2fdcb20d9ade4baa to f347ff1ac7ed67cb72237538815fe129c8c4d744a40d19c11ad77e5de17fc2f2. 161 paths verified by mode, bytes and full revision. Scoped cargo fmt passed with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 15
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cover/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/atlas_control.py
    CHECK_CHANGED_FILES="$(vepo ls f347ff1ac7ed67cb72237538815fe129c8c4d744a40d19c11ad77e5de17fc2f2 research/lean)" vepo check

Lean 4.37.1 clean replay of 125 modules and 726 named theorems. 74 axiom-free. Overlapping counts propext 651, Quot.sound 601 and Classical.choice 558. Main results use these standard axioms. Next test the ordered sibling criterion and exact discovery on constrained paths in verified Round 16 Computation.
