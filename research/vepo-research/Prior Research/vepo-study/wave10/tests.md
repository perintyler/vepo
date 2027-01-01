# Blind Rust regression-test review

## N — Accept pending the required baseline and winner runs

The fixture creates a disposable Git repository and a dependency-free-to-resolve Cargo workspace. It clears inherited Git variables, disables global and system Git configuration, and runs the copied check scripts with Cargo offline. The tracked edit, untracked crate file, and untracked docs filename all reach the scripts through Git discovery. The assertions cover the path count, lint selection, reverse-dependent test selection, and renderer behavior for newline, carriage return, and tab.

The expected baseline failure is the command-list assertion. Git quotes all three filenames in the baseline's line-delimited output, even with `core.quotePath` disabled. The selector receives the quotes as part of each path, so neither crate path matches and only formatting is scheduled.

N omits invalid UTF-8. Keep a Linux invalid-byte case in held validation. Ignoring the fixture's root `Cargo.lock` before the baseline commit would also protect the three-path expectation from any future change in fixture metadata generation. Current metadata uses `--no-deps` and the fixture declares only a local path dependency.

## M — Reject as submitted on fixture isolation

M uses real tracked and untracked Git paths, tests each independently, covers an invalid UTF-8 name on Linux, and ignores a generated root lockfile. On base, the first tracked filename is quoted, the selector misses the crate, and the command-list assertion should fail.

The subprocess helper removes only `GIT_DIR`, `GIT_WORK_TREE`, and `GIT_INDEX_FILE`. Inherited `GIT_COMMON_DIR` or `GIT_OBJECT_DIRECTORY` can send fixture operations to a different repository's storage or make initialization fail. Environment-supplied configuration through `GIT_CONFIG_COUNT` and its companion variables also survives. Clear the Git environment before applying fixture-specific settings, as N does.

The review was static. The baseline failure and winning implementation pass remain execution gates under the plan.
