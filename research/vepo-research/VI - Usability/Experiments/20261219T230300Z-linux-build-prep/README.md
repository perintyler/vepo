# Prepare exact builds on the assigned Linux VM

On the Director-assigned VM, use a dedicated disposable Git checkout at upstream commit `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. Confirm the toolchain and normal-user containment according to the existing archive instructions. This script applies the two reviewed patches in place to that checkout. It leaves the final source available for inspection and uses a build directory outside the checkout.

    python3.13 -B prepare-builds.py --source /path/to/disposable-checkout \
        --archive /path/to/20261219T092216Z-portable-hook-replay.zip \
        --output /path/to/new-build-output

It checks the upstream revision and clean worktree, validates the archive and patch hashes, and uses locked Cargo builds. It retains three separately hashed binaries named `vepo-pin`, `vepo-v5`, and `vepo-hook`, plus build logs and `builds.json`. An interrupted or failed stage leaves its build log and preceding receipts. Resume from a fresh disposable checkout and output directory.

Pass those binary paths to the existing [sequential runner](../20261219T225600Z-single-vm-replay/README.md). Keep the two replays and their receipts separate, and retrieve results before the VM's expiry.

The local harness test used a Cargo stand-in with the known macOS binaries. It exercised source staging, version readback and binary retention. All 13 staged source files and executable flags matched the saved final hook candidate, and the dirty-checkout negative control was rejected. Real Linux compilation and replay still require the assigned VM.
