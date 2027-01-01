# Search for an intermediate source state

From a Vepo Slot at this revision, run

```sh
python3.13 -B research/possibility/source_bridge.py
```

The default example uses two Vepo Git revisions, `70b281676775c0da461cb3fb926d25bfb08cf0ba` and `d1d842d09b8d96d259c53bb8850b6d67fad241c5`. Supply two full IDs with `--revisions OLDER NEWER`. The reader uses the local Vepo CLI and an isolated offline Syn helper. The command emits JSON and does not run the synthesized software.

## What the radii mean

A donor fixes the observed Rust files reached from the modeled roots. Many choices of source switches and gates can give those observations. Each side may choose its own starting assignment consistent with its donor. Distance is Hamming distance on these physical model bits, including gates. The objective is to minimize the larger of the two distances under the attached model's final clauses, including provider requirements. A tie is resolved by total distance then distance from the first donor. The command returns one witness per side.

- `--mode physical` requires a single final assignment.
- `--mode visible` requires the same final occurrence truth vector. The two physical realizations may differ.
- `--mode both` is the default. The radius gap measures the extra cost to require a single assignment. The two optimizations can select different output images.

In the default case the two outputs have identical attached bytes. The visible distances are 42 and 42 with 31 differing endpoint bits. The physical distances are 42 and 43. A zero radius gap would also be possible with different visible-mode realizations.

Each side reports active starting and final bit IDs under the returned mapping, the flips, actual changed paths, labelled bytes, caller changes and source audit. The command verifies both starting images and compares both observed final file maps byte for byte. It reparses the selected images and checks the modeled lexical and dependency conditions. Caller truths may change. Type checking, behavioral equivalence, intermediate steps of a migration and unobserved files remain outside the guarantee. A resource refusal returns `unknown`. Invalid inputs and failed invariants raise errors.

## How to read the frontier

A triple `[l,h,s]` in `frontier_runs` represents every efficient pair `(i,s-i)` for integer `l <= i <= h`. Adjacent diagonal points can share a single run. There is no claim about multiplicity. To reconstruct a requested point the proof searches incoming products even when a run has several origins.

Both encodings share the final bits, reversing their flip coordinates where donors differ. Auxiliary starting and payment variables are private. Eliminate hidden variables by pointwise independent minima in the two responses. Protect all final bits in physical mode and the first donor's occurrence change flags in visible mode. Each side can extend any common feasible final assignment with its own start. This justifies independent minima under those protected decisions. The same rule would be unsound for deciding a shared final bit in physical mode.

Only equal normalized response pairs share a Pareto table. For every continuation the two offsets then receive the same additional vector, preserving dominance. Sum independent runs by adding their endpoints and totals. Sweep their union in order of the first coordinate and retain strict decreases of the second. For M candidate run pairs the sweep costs O(M log(2+M)) and O(M) scratch. Sparse frontiers can degenerate to singleton runs. The response diagrams and product counts can still grow exponentially. `--delay` controls the degree penalty for protected decisions, default 2. Operation counters separate diagram work from run products and witness recovery.

Run the focused checks with

```sh
python3.13 -B -m unittest discover -s research/possibility -p test_source_bridge.py
```
