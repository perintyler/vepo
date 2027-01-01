# Certifying reuse by counting distinct refined keys

19 December 2026. Combines verified Round 2 Algebra and Foundations, Round 3 Possibility and Round 16 Foundations. Release SHA-256 values for the four texts respectively 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, d3048497eba2ff815377d533027efd21e480e2b998e4f890cd2bf31f33b17ff7 and 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1. Manifests in EVIDENCE.sha256.

## Exact test

For a stored key f and an extra observation g, compare the sum of distinct f keys across batches to the corresponding sum for ordered pairs (f,g). The paired construction is essential. Two different labelings 0011 and 0101 have identical standalone occupancy for every batch size under independent uniform draws, yet neither determines the other. Comparing the paired key detects the split.

* On any finite list of batches the totals coincide exactly when g is constant on each connected component formed by linking records of equal f appearing together in some batch. Every batch has nonnegative increase. Repetitions are harmless.
* For a fixed f, equality guarantees g factors through f on a designated pool for every predicate g iff each f class there is connected. Paths may pass through outside records if batches contain them. The forward certification works for arbitrary g. Testing for all f as well requires direct pair coverage of all distinct pool records. The initial conjecture imposed that stronger requirement even for fixed f. Two batches {x,y} and {y,z} suffice for a constant f on all three points.
* Under independent uniform draws with replacement, any one size b≥2 detects every split on the pool. Suppose the pool contains T distinct records and there is a split pair. The smallest possible positive increase of the expected count is exactly
  1 − 2((T−1)/T)^b + ((T−2)/T)^b.
  Equality holds iff there is just one unordered split pair. Repeated values for either key alone remain allowed. The exact comparison uses integer totals over all ordered draws. No claim is made that a small Monte Carlo sample suffices.

## Kernel-checked map

Namespace Refinement. RefineGap.localLaw proves the one-batch result using Cache.pack directly. Adding a record raises the difference by one only if its old key has appeared and the paired one has not. BatchLinks.exactBatches, paths and connectivity turn this nonnegative difference into the component condition. An entire reachable component supplies the separating predicate when the condition fails. BatchSupport.allKeys uses a predicate isolating exactly a missing pair. iid provides a witness for every pair by padding an ordered two-draw prefix. ExtraKey.total identifies the resulting aggregate with Occupancy.Batch.occupancy on mapped lists, with no decidable equality assumption on key functions.

PairCount.pairs counts draws containing both fixed records by inclusion and exclusion using the prior misses theorem and a two-record version. RefineSharp.least and sharp compare each batch to this event indicator. A second split pair supplies a strictly positive excess via a batch supported on it alone. Only a single split pair bounds every increase by one. ExtraKey.tight realizes the minimum for any two distinct records by coalescing them in f and using identity as the extra observation.

HistoryForecast.status pairs the Round 2 signature with the full Joint.code from the earlier four-program bridge. There is no increase precisely when the diagnostic schedule agrees for all substitutable pairs in the population. The contract already requires pass predicates to respect history substitution. completeHistory reverses the pairing. Adding the signature to an observation key is free iff agreement on that request contract implies full history substitutability for those pairs. extension handles arbitrary extra responses. RequestForecast.keyLaw connects directly to the complete union key for a list of legal masks. hullLaw further reduces to the hull criterion when both constructed masks occur there.

HistoryForecast.decoder needs a default for absent keys. policy uses equality for the whole additional response function to construct a decoder, preserve the adaptive interaction transcript on any supplied input sequence of pool members or explicit errors, and simulate attainable rewards under weakly increased entry and byte capacities and no increase of per-key weight. This last direction starts with a feasible source plan. The rule never suppresses acquisition, predicts an unavailable diagnostic or licenses reuse outside the population.

## Tests and challenge

A fresh Sol independently identified connectivity and the single-pair equality condition. A separate Sol checked the theorem types including out-of-pool intermediates, explicit failure schedules and capacity restrictions. Costs unknown. [Huhtala et al., TANE](https://www.cs.helsinki.fi/u/htoivone/pubs/tane_99.pdf) test functional dependencies via partitions. Here observations arrive in overlapping batches, giving the connectivity condition and a sharp occupancy penalty that carries into the history contract. No priority claim.

refinement_control.py ran 15,696 graph/partition/label checks and 762 independent-draw cases through four records. An initial implementation accidentally consumed a Python product iterator before the second tally. Materializing it once fixes the comparison. All controls pass.

The isolated CLI fixture imports the earlier four-history construction and reads immutable IDs for base, two independent changes writing 1, and a revert of the first. Markers are 0,1,1,0. Composing each with that same revert gives 0,0,1,0. Exactly the two identical new writes split. Exhaustive aggregate gaps for batch sizes 1 through 5 are 0,2,18,110,570, matching the bound. The compositions and bytes are actual local Vepo observations on clean build 2bb27f6. The batch counts are a separate computation over those observations. This is no native forecast, equivalence, cache or failure-injection theorem.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3181 from 4f4a73a0d76185beb8ebd8519da6beadecb291c53948a6489a9969350d52ccff to acd8659399e1928af722e5a902a209248762a86fc222c592c02609243ff12ea8. 208 paths verified by mode, bytes and full revision. Scoped cargo fmt passed with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    for round in 2 3 16; do python3.13 -B ~/repos/vepo-research/Tools/exchange.py check "$round"; done
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-refinement/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/refinement_control.py
    CHECK_CHANGED_FILES="$(vepo ls acd8659399e1928af722e5a902a209248762a86fc222c592c02609243ff12ea8 research/lean)" vepo check

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean replay checked 927 theorems in 168 modules. 78 axiom free, others within propext, Classical.choice and Quot.sound. No recurring Vepo failure in usage review.
