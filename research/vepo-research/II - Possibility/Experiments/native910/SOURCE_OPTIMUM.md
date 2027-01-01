# Synthesize a priced Rust midpoint

From the Slot root, with the offline grammar dependencies available, run

```sh
CARGO_BUILD_JOBS=1 python3.13 -B research/possibility/source_optimum.py \
  --revisions 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 \
  --objective size --emit
python3.13 -B -m unittest discover -s research/possibility -p test_source_optimum.py
```

The command prints one JSON object. It shares the donor inference, saturated
reachability, route expansion and audit described in [SOURCE_ROUTE](SOURCE_ROUTE.md).
First minimize total flips, then peak batch size. Among boundaries at floor
or ceiling of half the minimum total on such routes, minimize one price.

* `changed` (default) sums the lengths of chunk occurrences in the symmetric
  difference of `active` and `older`. A replacement pays both lengths.
* `size` sums the lengths of all active occurrences.
* `occurrences` counts changed occurrences with unit weight.

The answer gives all three prices of the selected mask. Only the chosen
objective is minimized. `optima` counts distinct winning occurrence masks.
For example, selecting either copy of a repeated line can give identical
bytes. Keep the mask and mapping alongside the emitted bytes. The optional
`files_base64` maps attached Rust paths to base64 strings. The command checks
the assembled image against the audited midpoint and writes no source files.
The example yields one size optimum of 2050004 bytes in 66 files.
It is a projection of the source tree. A successful audit of the selected
schedule checks syntax and modeled provider obligations at every boundary.
Build success and behavioral correctness remain open.

## Counting and selection

Use zero-based `--rank K` among winners, default `optima // 2`. Store the
input IDs, implementation revision, mapping, objective and order `tight-v1`.
Ranks from other commands use different orders. Report `empty_band` when
there is no balanced position and `unknown` on an unsupported certificate or
resource refusal. An invalid rank in a nonempty family raises an error.

Each visible choice carries two minimum distances, one from each donor.
An interval certificate licenses independent minimization over hidden
choices. For example, forcing two hidden switches to move together can leave
a gap between the extrema. Reject uncertified cases. In the ordered proof,
a normalized choice with distances a,b spans [a,W−b] for W = max(a+b)
over choices. Independent products add widths. At a sum, shift the lower
endpoint by the forward edge cost and pad with [0,k] to align widths,
deducting both edge costs when computing k. This represents one object with
an interval of feasible degrees. At the root restore the incoming costs and
extend to the physical distance. For a target band [L,H], append [0,H−L]
and read degree H. Only root intervals have a physical interpretation.

At degree t, an ordered pair of intervals X,Y has a unique least feasible
left degree max(min X, t−max Y). Keep a split exactly when the left is at
its lower endpoint or the right is at its upper endpoint. The product is
at its lower endpoint when both are at their lower endpoints, likewise for
upper. Every optimal pair uses optimal factors at this split. Replacing a
factor with a cheaper one at the same degree would improve the pair, even
if its canonical split changed. Thus keep only the minimum price and counts
of all winners, lower, upper and both. At a product count the lower-left
pairs plus the remaining upper-right pairs. Sum disjoint alternatives on
ties. Choose by the four endpoint classes (neither, lower only, upper only,
both), proof branch order, increasing left degree, left and right classes,
then left-major product rank. Recover the physical lift independently.

The compiler can still grow exponentially. Each pricing gate costs up to
quadratic work in degree. Caps include 200000 proof pairs, 160000 arithmetic
gates, two million degree records of up to five integers each, 40 million
product positions, 8192 degree and bit limits and periodic 360 MiB process
high-water checks. Counters for discovery, reachability, pricing, reconstruction
and audit are separate. Population size alone implies no savings.
