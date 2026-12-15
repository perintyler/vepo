# Dependency selection in Slots

A Slot projects source. The package manager determines which dependencies a process loads. Test the actual runtime before relying on a custom workspace layout.

| Inputs | Behavior and limits |
|---|---|
| npm package-lock and shrinkwrap | A divergent root lock selects a private install with npm ci. Shrinkwrap takes precedence inside npm. |
| pnpm | Includes the root workspace file and compares the installed pnpm lock where available. |
| Yarn | Uses frozen installs for Classic and immutable installs when .yarnrc.yml exists. PnP and custom linker state need project-specific verification. |
| Bun | Hashes the bytes of bun.lock and bun.lockb. Uses frozen installs. |
| uv and Poetry | Vepo refuses changed root Python inputs when the host has a virtual environment. Prepare a separate isolated environment in a Git worktree. Vepo does not install these managers or resolve their dependencies. |
| Cargo | Cargo resolves the projected manifests and lock. Use a private target directory and cargo test --locked. Vepo does not validate features, build script output or global caches. |
| Bundler | Use bundle exec with a private bundle. Vepo reports divergent root Gemfile inputs but does not install or partition gems. |

The default root JS cache stores node_modules. Workspace-only changes, patches, path dependencies and PnP state can have effects outside this cache. A warning is advisory. Changing these inputs requires a project-specific installation check. For deliberate dependency edits use --writable-deps and run the package manager explicitly. Checkpoint and reopen long-lived Slots after dependency changes.

## Reproduce

With the package managers on PATH, run the local fixture from the repository root.

```sh
python3 scripts/dependency_isolation.py --vepo target/debug/vepo
cargo test -p vepo-cli --test e2e diverged_lockfile
cargo test -p vepo-cli --test e2e python_lock_changes
cargo test -p vepo-cli --test e2e lease_refuses_to_run
```

The fixture builds three local file dependencies. It runs Node against Delta environments 2, 3, 2 and 1 and checks the host still reads version 1 after every invocation. Pass --managers followed by a subset of npm, pnpm, yarn and bun to target installed tools. Package manager launchers such as Corepack may need to provision their own binaries.
