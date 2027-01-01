# Synthetic observer results

The Director replay on Python 3.13.12 compared incremental update with an independent full scan on all 46,656 ordered pairs of three-path views. Complete change footprints gave equal hits and diagnostics in every case. A clipped cache disagreed on 1,216 pairs. The first failure retained only hit b and then deleted b while c remained a hit. A separate fixed-revision case kept a stale hit after its input became unavailable. The code, predictions and machine-readable evidence are adjacent.

The sparse control replaces one old row after three footprint comparisons. The dense control replaces all three rows after the same comparisons. Full scan projects three paths in either case. The incremental approach also pays for an initial full scan and three retained rows. This count establishes the number of source projections avoided given the footprint. An adapter must pay for the footprint and output assembly.

## Independent challenge

A fresh Luna reviewer derived the four distinct observer contributions before seeing the implementation or outcomes. Absence, a regular nonmatch and a symlink map to the same contribution. An omitted path is safe if its contribution stays identical or the observer output provably masks its change. A hit behind a guaranteed earlier hit can be masked. An unavailable entry stays observable at any position. The reviewer also found executable-bit changes as a separate counterexample to caching on content alone.

Under independent uniform old and new states, the reviewer obtained an expected 2.5 changed states and 2 changed contributions per three-path pair. The first mean is confirmed by the observed width histogram. The second follows from contribution class sizes 3, 1, 1, 1. Both are averages over the exhaustive domain. The separately registered sparse control conditions on exactly one changed state.

For the all-diagnostics observer with independently varying availability and no changed-path signal or retention guarantee, an exact algorithm must check each path in the all-available case. If it skips any path, making just that path unavailable yields the same probe responses and a different diagnostics list. This lower bound is relative to that probe interface. A complete availability-change feed or an enforceable availability guarantee changes the interface. It also gives the adapter a concrete input to cost and falsify.

## Transfer to Vepo

At `576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a`, source inspection found that `VirtualView::leaf` provides typed projection and can return a `DirectError`. A per-path observer can use that interface and define its own diagnostic aggregation. The native capped grep stops once it has enough hits and returns a projection error only for failed inputs it encounters. Its completeness helper requests one extra match to detect clipping. The synthetic all-diagnostics contract therefore requires a separate adapter and a matched typed-leaf baseline. See `crates/vepo-direct/src/lib.rs` at lines 2961, 3844 and 4006.

The reviewer proposed retaining the same saved revision, losing availability of its earliest match, and then restoring it while a later matching path stays available. Check the winner and diagnostic on both transitions. Run this on a dedicated fixture after the exchange and distinguish repository-object availability from overlay-payload availability. No candidate Vepo revision or joined revision has been tested yet.

Replay from the research root with `python3.13 -B 'Joint Experiments/20261219-observation-reuse-oracle.py'`.

| Artifact | SHA-256 |
|---|---|
| Plan | `883efca3e99f922e4f48a73d063ca93b9286e74634075e0b255b9986da710060` |
| Oracle | `3fb761971010c7febb65706955ff1aba28e871c6e6de0861a6cacedea17f1de5` |
| Evidence | `1e513d0e51f08a06262595fde66e6a401026af28f720e7f8cd3537815d7df691` |
