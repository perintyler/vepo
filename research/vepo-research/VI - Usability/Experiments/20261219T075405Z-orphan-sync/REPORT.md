# Finding the previous Slot after a lease crash

## Scope and prediction

In two prior macOS fixtures a checkpoint interrupted before publication left bytes in the old checkout. Creating a replacement restored only the previous saved revision and displaced the old path in `vepo status --json`. The failed named sync gave no location. We predicted one fewer command to locate preserved work if that error could safely report the last known checkout before restart.

The candidate is `vfr-usability-orphan-sync` at `4ddd7f3636c34017e1ceb5ce654e64468de18c05fc76ff1b4fe3d6eca19d9ce3`, built from clean upstream Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. The baseline replay used the clean pinned Vepo at the same upstream revision. The assigned Usability Slot and baseline Deltas were preserved.

## Results

The standalone replay killed its private lease after writing unsaved bytes. It verified that failed sync preserved the expected saved revision and unsaved disk contents. With the baseline it needed sync plus filtered status to locate the checkout. With the candidate the same failed sync reported the checkout. Both cases suppressed a location after replacing the local marker with a different Delta and suppressed output on actual hook input. Both replacements retained the saved content, with the unsaved bytes still in the separate old checkout. The result is one fewer command to find the location in this bounded case, with recovery still requiring the documented steps.

The Rust lifecycle binary passed 34 cases, including the new named sync regression, missing-target and reassigned-marker controls, and existing active-lease overlap and recovery tests. Configured checks use an exact regression filter. Linux and stale metadata from pre-marker builds remain outside the tested scope.

## Replay and limits

    python3.13 -B replay_orphan_hint.py /absolute/path/to/pinned-vepo 0
    python3.13 -B replay_orphan_hint.py /absolute/path/to/candidate-vepo 1

The hint is specific to an explicit named sync when the lease is unavailable and the repo registration and on-disk checkout marker agree. It describes a snapshot. Capture the expected old path before creating a replacement and check ownership before preserving any bytes. A later checkout reuse can change the result. No files are moved by the hint.

[Patch](../../Outbox/20261219T075510Z-orphan-sync.patch). Rollback is to continue with the pin and use the documented scoped status lookup before making the replacement. The Director was asked to challenge the evidence and applicability independently before any product rollout.
