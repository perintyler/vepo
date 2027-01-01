# Verifying adaptive evidence on immutable inspection trees

A trial queries Boolean inputs conditionally. Each input is the stable syntax-fault label for one immutable revision and Python path. Before execution declare the input bits independent and supply an upper bound p_i per trial on returning no flag. These are model assumptions. Revisions and file names cannot certify them and all forecasts used here were synthetic.

## Claim and implementation

[reads.py](reads.py) computes c before reading the targets. It certifies no flags with probability at most (Π p_i)^(1/c), rounded up and intersected with the best individual upper bound. The code caches observations, validates the tree structure and exact ID/path bindings, and rejects malformed responses. It does not estimate the forecasts or change Vepo checks.

The reference [fractional matching inequality](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) uses static dependencies. A cyclic scan on three fair bits with each marked trial testing for another mark has at most two readers of any bit. The proposed c=2 would give (5/8)^(3/2)<1/2, below the actual simultaneous miss. Instead use the best verified choice from static incidence, depth-two completion, two reveal strategies and the recognized circle with divisor 21/8. [READS.md](READS.md) contains proofs, examples and limits. Sol cover_check separately validated the strategy argument including the requirement to fit on every completion. No optimality claim.

## Results and controls

Exact checks over 256 seeded random four-bit panels gave zero two-strategy coverage, all using static fallback. This negative control matters. A second structured set with 128 routed and 128 cyclic panels improved the divisor in all 256. Both sets enumerated all 16 inputs per panel under unequal independent product rates. No bound violations occurred. At size 64 the recognized circle gives static divisor 64, two-pass cost 3 and final divisor 21/8. The divisor measures evidence under model assumptions, with no claim about expected software defects or runtime.

A native harness started from the evidence directory first failed on an invalid JSON response. Replaying from the Slot succeeded. The amended implementation explains the context in the error and adds a regression. A shell delimiter error when archiving the amended evidence did not change the archived originals. The guarded MCP operation had succeeded, confirmed before copying. Final native replay on three targets observed only reads.py and test_reads.py, shared the first response across two trees and returned both flags false. Five native adapter calls total including the failure. Up to 5394912 structural units charged across the new tests and fixtures, including reserve. Model costs unknown.

Parent 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, intermediate 8dfeb25d394fa44ab8132ba3a4815a184f7c605a6f83bd0db103255a0c400d64, final f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded edits, full reads, explicit sync and matching modes. Both changed-path configured checks ran formatting only, with the existing host lockfile mismatch warning. Final direct suite passed 152 tests and Vepo syntax reported 72 clean files. The documented example passed.

From the Slot root with PYTHONPATH set to its research/foundations, run python3.13 -B on probe.py, structured.py and run.py here. Only run.py uses real targets. Direct suite via python3.13 -B -m unittest discover -s research/foundations -v. Configured check used the three changed paths in CHECK_CHANGED_FILES. EVIDENCE.sha256 digest ac835b3689895d86f04b38d01793bc280108e05464da5e06a847597dd18e6866.

Next ask how much can be gained by synthesizing reveal strategies instead of relying on two specified ones.
