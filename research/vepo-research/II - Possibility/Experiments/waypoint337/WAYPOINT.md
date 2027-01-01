# Navigating the indexed projections

Run `python3.13 -B research/possibility/waypoint.py` in the Slot. See SOURCE_ORDINAL.md for the pinned source, mapping and prerequisites. The default checks the hard waypoint and a pair of ranks. Supply `--via K --pair I J` to choose others. No candidate code executes. No file changes are applied to a checkout.

For an Atlas instance a, construct `r = Routes(a)`. Use `r.target(k)` to get the set of selected representative switches. For sets x and y, `r.between(x, y)` returns batches of representatives to toggle. The generator `r.patches(x, moves)` yields each new set and its complete path assignments, with None meaning deletion. Apply each dictionary atomically in this model. For a waypoint x, `r.waypoint(x)` gives a plan from the empty selection to the full selection and the number of batches before x. Pass the empty set as the starting state in that case. An empty selection renders the old revision. The byte maps are the Rust projections only.

## What the certificate proves

Every indexed state lies on a monotone route between donors with at most 47 batches, each touching at most eight files. Eight is optimal because mutually implying switches span eight labels and must change together. Per-file injectivity ensures such changes alter the file image. The supplied hard waypoint has selected switches in 145 files and unselected switches in 145. Any such monotone route through that state needs at least 19 batches before and 19 after. The worst minimum therefore lies in [38, 47]. There is no claim that these particular routes minimize batches or bytes.

For arbitrary pairs allow reversals. Each state can reach the full selection in at most 23 batches. Join two such routes there, reversing the second. This gives at most 46 batches through the newer revision even if the two selections are very similar. A direct route may be much shorter. Recompute the entire destination stream for every affected file even on a reversed step.

## Why three time strings suffice

The JSON strings assign times in sorted representative order from a through x for the two forward templates and a through w for the dual. All representatives at an equal time act together. The verifier recomputes representatives, clauses and path labels. It checks times and capacity on the entire template before removing any switches.

Write a mixed clause as all A imply some B. Take any valid target X. Restrict a forward template to its selected bits. If bit 1425 belongs to X, take that bit alone as the required choice wherever it occurs in B. Otherwise remove it from B, ignore clauses where it occurs in A and ignore clauses whose B empties. These latter antecedents cannot hold in X. The verifier requires the latest time in A to be at least the latest remaining time in B. Therefore whenever the antecedents have all been added, the selected witness guaranteed by X has already been added too.

For the second half, complement all bits. The dual clauses exchange A with B. Restrict the dual template to the bits absent from X, then reverse the restricted order to reach the full selection from X. These implications prove validity at all logical stops. They do not imply Rust validity, atomic publication by a storage system or observable consistency during individual writes.
