# Finite entry alphabet with guarded excess lengths

Experiment started 19 December, checked 20 December UTC. 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rays.reduction assumes two valid optional cost tables for the visible rows, preserving reach and shortest distances. Require D to bound every present entry of both tables. Under these assumptions mixed agreement for literal stopping is exactly the test on the following symbols. For s distinct visible IDs there are 2s+s²(D+1) possible symbols before reductions.

* An old input pays the raw row.
* A pair i,j,d with d between 0 and D offers i at prefix 1 and j at prefix 1+d. Use zero diagonals after entry.
* An extra step at i contributes one for candidates missing at completed i and zero otherwise. Each such symbol requires some pair with first endpoint i and d=D in the same list.

Require at least one old input and at least two actual inputs. Extra steps do not count toward arity. Compare the least total, then the least ID, retaining only winner ID or absence. The test still quantifies over unbounded lists.

Subtract the common excess from both prefix costs and put the cheaper leg first. Once d reaches D, no higher surcharge changes the price for a candidate available through i. Every other feasible price increases by exactly one per extra step. Unavailable prices stay unavailable. For reconstruction absorb an extra step into any matching pair, keeping its gap at least D so any number of steps can use the same pair. Neither the second endpoint nor the original placement of excess matters. Normalization preserves the winner, and packing and unpacking preserve all normalized prices pointwise.

## A cap alone fails

Sol proposed an obstruction with a missing cheap route. We reduced it to two visible rows 2 and 3. Row 2 pays 0 to ID 0 and p to ID 1, with p=1 or 2. Row 3 pays 0 to ID 2 and 2 to ID 1. Other raw entries are missing. Clip.fails proves equal off-diagonal reach and completed winning scores and IDs, plus winner-ID agreement for every tick-free word of length at least two with normalized differences ≤2. Yet old 2 and pair 3,2,4 give costs (5,4) versus (5,5) to IDs 0 and 1. This refutes the maximum-cell cutoff without extra steps. It leaves larger cutoffs open. Distinct IDs can have zero raw cost here. A fresh Sol reviewed the alphabet, arity and sharpness scope. The exact completed test concerns winning costs only.

ray_control.py compared 3,328 sparse route costs and 41,356 bounded words, then replayed the gap-four witness by traversal.

The Round 2 visible interface supplies the IDs, old rows, ordered inputs, lexical ties, missing paths and future parent choices. We vary the stopping convention only on abstract rows where a zero diagonal need not exist. All claims here are mathematical. A native self-path already gives the stop for free. See historytest for earlier disposable graph checks. No native implementation of the counterexample tables is asserted. [Erik Paul, Theorems 1–2](https://www.informatik.uni-leipzig.de/~epaul/MaxPlusTree_full.pdf) uses dominance in both directions for weighted automata. Here route restriction and legal realization must respect visible endpoints and fresh winners, and we compare ranked IDs including absence. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3467 from 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc to 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905. Sync and all 1024 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 878 modules, 3,848 theorems. Dependencies overlap, propext 3,638, Classical.choice 3,324, Quot.sound 3,462, 206 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-litrays/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/ray_control.py
    CHECK_CHANGED_FILES="$(vepo ls 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905 research/lean)" vepo check

Next decide the remaining unbounded word problem.
