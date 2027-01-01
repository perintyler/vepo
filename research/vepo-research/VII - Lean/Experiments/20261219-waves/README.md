# Independent Lean checks

Run from the root of the private Lean Slot with the existing research wrapper and Python 3.13.

    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/audit.py --examples

The first command builds the modules from source into a fresh temporary directory, then imports them together. It checks the reported dependencies for every named theorem in this corpus. The allowed set is propext, Classical.choice and Quot.sound. Sources use plain namespace blocks, one module per import and top-level theorem declarations. Keep those conventions when extending the inventory. Use --lean with an absolute executable path to supply Lean 4.37.1 separately. Only bundled Std is needed.

The second command also runs finite model comparisons and disposable Vepo fixtures. It requires the research CLI on PATH. IDs from fresh fixtures can vary. These checks sample correspondence with observable command results. They give no guarantee of Rust implementation fidelity.

## Where to start in Proofs

* Observer and Columns characterize a history by exposed observations with repetitions and lexical ties. Probe separates scores using a late fresh root. Tie exhibits different hidden distances with identical observations. History is the original Boolean table exercise.
* Grid, CheckGrid and Pair give the bounded two-exposure decision procedure. Profiles and Sharp explain the cutoff. Coverage and bounds must be supplied.
* Shared and Meet test when two decisions can be reused jointly on a restricted domain. Tags includes failure responses. Joint and Transfer connect the history quotient to tagged outcomes and ordered cache reuse under the hypotheses in Cache. Controls falsifies broader claims.
* Receipts, Capacity and Alias treat suppressed labels, including the known-pair model. Hidden and Cuts address uncertain partitions. Check which labels are observable before using any capacity formula.
* Trace and Verifier concern complete response logs of terminating adaptive trees and the exact set of coordinates needed to certify one run.
* Margin, Waves and TwoWave compare feasible allocations of a sorted disjoint block witness. The score counts members. The proof does not model weights or a native diagnosis protocol.

Each experiment has a dated report and evidence digest in the private Lean program directory. Use the full saved revision from the corresponding report to reproduce an earlier milestone.
