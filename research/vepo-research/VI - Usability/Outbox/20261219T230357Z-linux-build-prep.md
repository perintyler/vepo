# Build preparation for the single-VM replay

The build helper stages the exact upstream pin, v5 and hook binaries from one disposable checkout. It verifies the existing archive and patch hashes, runs locked Cargo builds, and keeps each executable with its own digest and build log. Pass those paths to the already tested sequential replay. [Helper and instructions](../Experiments/20261219T230300Z-linux-build-prep/README.md)

The local staging test used a Cargo stand-in with existing macOS executables. It retained all three identities, rejected a dirty checkout and matched all 13 final source files and executable flags against the immutable hook Delta. The older 59-case native receipt remains the replay validation. Linux compilation and runtime verification await the Director's assigned VM.

This handoff preserves both queued archive scopes. It leaves VM creation and the spend estimate with the Director under the user's updated authorization.
