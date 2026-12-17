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

## Frozen pnpm diagnostics on Linux

This opt-in path runs a command on a saved Delta or an exact draft token. Tools see files under `/work` on a new FUSE mount. Git supplies the base files, the selected revision supplies edits, and a verified pnpm installation supplies dependencies. Every invocation owns its generated files. Keep the build and tests together in one invocation if the tests need the build outputs.

### Requirements

Use a trusted project on Linux with FUSE 3, unprivileged user namespaces, a merged /usr layout, system OpenSSL configuration and bubblewrap at `/usr/bin/bwrap`. Set `VEPO_PNPM_TOOLS` to an absolute directory containing trusted standalone executables named `node` and `pnpm`. Keep those executables stable. The initial trial used Node 26.15.0 and pnpm 12.8.1. The root packageManager must pin that installation's pnpm version. Corepack shims, interactive terminals, Git operations inside the mount, credentials, services, setup hooks and automatic native fallback are outside this path.

### Example

~~~sh
export VEPO_PNPM_TOOLS=/opt/vepo-tools
installation=$(vepo prepare-pnpm task) || exit 1
vepo run task --no-capture --installation "$installation" -- \
  sh -ec 'pnpm --dir sdk run build && pnpm --dir consumer run test'
~~~

Preparation uses network access, a private home and a frozen lockfile. It projects installation inputs into a temporary directory and runs pnpm with installation scripts and pnpmfile hooks disabled. Use repeated `--filter <exact-package-name>` arguments to select workspace packages. pnpm includes each selected package’s workspace dependencies. Preparation rejects a requested name outside the workspace even when other names match. Include additional independent packages explicitly or omit filters for the entire workspace. A successful diagnostic only covers the selected graph. Projects requiring native installation scripts or generated prerequisites outside this graph need a different workflow.

Prepared installations live under `.vepo/pnpm/<id>`. Preparation and execution read the revision's manifests, workspace and lock files, supported .npmrc settings and patch files. A new nested manifest, changed dependency settings, missing package, changed executable mode, redirected link or mismatched toolchain requires new preparation. Source-only changes can reuse the installation. No host node_modules directory is used.

Version 4 records that filtered preparation includes workspace dependencies. Regenerate filtered version 3 installations with `prepare-pnpm`. Unfiltered version 3 installations remain usable. Both versions store the prepared files in one package image with a checked index. Paths with identical contents share one payload and retain independent permissions and private writes. The preparation directory is discarded. Only direct relative links to workspace or installed directories are supported. Every run verifies all indexed bytes before launch. The operating system can share cached image pages between processes. Vepo reads from the open image descriptor and checks a file again before retaining its bytes on first use. A failed package read invalidates the diagnostic even if the child ignores the error. Memory still scales with the working set of each active command.

For a draft, supply its name in place of the task and add `--draft-token <token>` to both commands. For MCP, prepare with the CLI and pass the installation ID to `vepo_run` with `capture` set to false. Use `draft_token` only when `delta` names a draft.

~~~json
{"delta":"task","installation":"<64 hex characters>","capture":false,"command":["pnpm","--dir","sdk","run","build"]}
~~~

Execution has private scratch space and an isolated network namespace. Child writes disappear on retirement, including edits to dependencies. Save intentional source edits with Vepo. After a crash, the next attempt checks for abandoned mounts in this repository. An active owner or an unrecognised mount prevents cleanup of that root.

The last 256 completed diagnostics are recorded in the store's virtual_diagnostics table. The transaction checks the selected Delta or draft token again. A command that exits zero on an obsolete revision still returns an error. Receipts contain identity and output digests. They never authorize publication. Verify the final integrated candidate separately. Omitting the installation option preserves ordinary execution behavior.

For a frozen diagnostic over MCP, send a `notifications/cancelled` notification with the original `requestId` on the same connection. The server checks cancellation before launching the command, while waiting, and after retirement before accepting a result. An observed cancellation returns a tool error without recording a completed diagnostic. Late notifications cannot revoke completed results. Other execution modes retain their existing behavior.


### Reproduce the Linux pnpm acceptance check

On a disposable Linux x86-64 host with glibc and the prerequisites above, run the following from the repository root. The installer downloads standalone binaries into a fresh directory and verifies both archive digests. Dependencies come from the public registry using the [fixture lockfile](../scripts/virtual-pnpm/fixture/pnpm-lock.yaml).

~~~sh
set -eu
cargo build --locked --bin vepo
tmp=$(mktemp -d)
export VEPO_PNPM_TOOLS="$tmp/tools"
bash scripts/virtual-pnpm/install-tools.sh "$VEPO_PNPM_TOOLS"
python3 scripts/virtual-pnpm/check.py target/debug/vepo
rm -r "$VEPO_PNPM_TOOLS"
rmdir "$tmp"
~~~

The [test](../scripts/virtual-pnpm/check.py) holds an MCP build open while the CLI repairs a type error and builds the conflicting revision. It checks runtime values, resolved declaration paths and types, Vitest results and private outputs. It repeats the build against the same revision in two simultaneous attempts. A failed retirement preserves the temporary repository for diagnosis.
