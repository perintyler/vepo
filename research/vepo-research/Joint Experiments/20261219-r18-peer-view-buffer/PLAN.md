# Does another checked view change which buffers are available to the original?

The earlier native fixture established that a large Git tree leaves a buffer history that affects a later tiny directory. This follow-up connects that result to the earlier ordered binder experiment. Reuse the exact loose repository, saved Delta, three paths and initial successful reads from `1eb6820a33a891403b7592c099c7f2c95f5ad10d7b173586c3c0f9bbdebc93b7`. The previous five lanes remain in place. The added lanes ask whether opening and dropping another checked view on a shared repository changes the original view's later path behavior.

Prepare the original view with the early, heavy and late reads. Its late tree is currently readable but still outside the per-view cache. Then open a checked peer with the same exact Delta and zero overlays.

| Lane | Prospective peer root allocation | Prediction after one failed late lookup and exact restoration |
|---|---|---|
| Same repository, peer stays live | Over 4 MiB | Original view retains the late tree. Two restored reads cost 2 and 1 acquisitions. |
| Same repository, peer drops before the hold | Over 4 MiB before drop | Original view leaves the late tree uncached. Two restored reads each cost 2 acquisitions. |
| Separate repository, peer stays live | Under 4 MiB | Original view leaves the late tree uncached. Two restored reads each cost 2 acquisitions. |

Measure the peer root's real decoded length and capacity through the native view and its initially empty descendant cache. Construct all views before moving only the late tree object. Leave its leaf blob present. The failed lookup must name the exact held object and acquire nothing. Restore exactly the held bytes and compare returned leaf bytes, mode, per-view retained counts and actual acquisition work. Do not inspect or perturb the freelist. Cached early paths remain available. The interpretation is that the peer root keeps an allocation that otherwise remains available to the shared reader. The root's capacity is measured directly. The population and disposition of unreached buffers remain source-based explanations.

The test uses only disposable ordinary loose Git objects and the native checked-view entry point. There is no new behavior or API change. Run the narrow exact configured gate with two workers, one test thread and no new cloud reservation. An independent read-only audit checks the prediction and exact terminal evidence.
