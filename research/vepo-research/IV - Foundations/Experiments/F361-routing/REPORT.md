# Checking explicit version paths and publication independence

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543 from 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 67ae902b856a81d79ec527e228050b0fc89ede4df5f540a47c879a093e2722e4.

New research/foundations/routing.py implements F358's exact component decision, plus an atomic batch checker, safe serial order and all-subsets flag. See ROUTING.md and test_routing.py. Explicit undirected state transitions, one outgoing dependency or terminal per version. No runtime deployment, implicit block enumeration or claims about arbitrary software dependency graphs.

The all-subsets condition is the strong loop freedom condition of [Scheduling Loop-free Network Updates, section 2.1](https://schmiste.github.io/podc15.pdf). In one batch the union of old and new edges has a directed cycle iff some partial publication does, since each vertex on a simple cycle can select its indicated outgoing edge independently. In destination topological order each changed module immediately gets a final route. These batch checks are adaptations of existing ideas. The additional decision concerns migrations with arbitrary detours through local configuration graphs. See F358 for the proof. The Sol routes361 fixture shows why one pass of local pruning fails. A local bridge choice becomes unusable, eliminating another module's only escape on the second pass.

## Reproduction

From the named Slot run PYTHONPATH="$PWD/research/foundations" python3.13 -B -P /absolute/path/to/offline.py with this experiment's script, compare first.txt. All 512 three-module local graph triples on three possible distinct targets plus 27 path variants including repeated targets. Explicit reachability agreed across 141322 valid endpoint pairs. The 47120 direct batches included 11256 failing arbitrary-subset publication. All returned serial orders worked. 312828 units including replay. Python 3.13.12. Inference unknown.

The guarded three-path edit was checked by immutable reads and named Slot sync, confirming bytes, nonexecutable modes and ID. Configured vepo check with CHECK_CHANGED_FILES on the three paths ran Rust formatting only. Direct python3.13 -B -m unittest discover -s research/foundations -v ran 332 tests successfully, the guide passed and vepo syntax was clean on 134 Python paths. Next price temporary fallback versions as a resource to compress robust rollout depth.
