# Bounded planning for software checks selected by prior results

[routes.py](routes.py) computes optimal fixed wave labels for a rooted tree of opaque transition functions and executes a plan on the inputs that can still occur. It accepts a logical cost bound before any read. [ROUTES.md](ROUTES.md) describes the generic callback and the Vepo adapter. Each syntax menu maps an incoming state to a full revision and file. Clean and faulty receipts select outgoing states. Repeated reads use a cache local to the invocation. The syntax model constrains possible transitions and can yield a conservative maximum.

## Algorithm

The chain planner uses the F162 interval recurrence. For trees store a vector of possible incoming counts, one per candidate wave, initialized to ones. After choosing label w at a node with output size m, all child counts at t≤w become m. Counts at t>w become the minimum of m and the prior count at t. This exactly implements the minimum-width formula. A pending table can output any label on the realized input and a completed table can propagate only the image of its incoming set. Equality holds simultaneously for the clamp maps x↦min(x,m−1) because every propagated set is an initial segment.

Minimize the weighted current width plus the sum of optimal child subtree prices under the new vector. Earlier labels giving equal width dominate later ones as every subsequent width is monotone in the incoming vector. Tree complexity is limited to 300000 candidate and child transitions. Memoized vectors could otherwise grow rapidly. Execution uses exact sets and records the requested pairs. Each new set at a previously completed node is contained in its former set, proving coverage and equality with serial evaluation. Fixed labels can cost strictly more than coordinated guesses across branches as shown in F163. The implementation deliberately reports the fixed optimum.

[Multipath execution](https://www.cs.virginia.edu/~skadron/Papers/ahuja_skadron_ics98_multipath.pdf) also executes alternative futures. Our control is the maximum price of state table probes within a specified number of batches on saved software targets. We make no timing claim.

## Checks

Sol routes_check supplied the two-wave fork with input widths 1,8,2,7,7. Labels (1,2,1,2,2) cost eight. An executor must preserve a two-element image at both leaves even though their parent finished in the previous wave. The native test used this shape. Seven grouped syntax calls covered a three-file batch, a five-file batch and a separate five-stage serial execution. Both gave (7,1,6,1,0). Stable synthetic cases also test faults, repeated sources across branches, invalid paths, revisions, replies and pre-dispatch refusal. Seed 165 holdout verified 210 planning instances by enumeration, with maximum attained on all 210 clamp tables and 5 strict savings among the 210 random tables. All outputs agreed with serial evaluation.

Run python3.13 -B holdout.py and native.py from the Slot root using their paths here and PYTHONPATH set to the Slot's research/foundations. Direct suite python3.13 -B -m unittest discover -s research/foundations -v passed 165 tests, including six new tests. The documented example passed. Native syntax was clean on 76 saved Python paths. Configured vepo check using the three changed files ran cargo fmt only, preserving the host Cargo.lock warning. Conservative new-work charge 410704 holdout units plus ≤1200000 across both new test runs, example and native adapter. Model costs unknown.

Parent dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627, saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. Three guarded new files verified by full ID and bytes through MCP, CLI and disk, mode nonexecutable. Explicit sync lifted zero, ref log confirmed parent. EVIDENCE.sha256 digest 3d4ad3043a92e2fde4aaf73150445b738131c751fff71225cd41e3652bd7b0d4.

Next challenge the topology assumption by allowing two state inputs to a stage or a table shared by several stages.
