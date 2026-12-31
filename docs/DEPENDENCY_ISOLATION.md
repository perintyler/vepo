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

## Virtual diagnostics on Linux

For trusted code on a Linux host with FUSE 3, unprivileged user namespaces, a merged /usr layout, system OpenSSL configuration and bubblewrap at `/usr/bin/bwrap`, run an ordinary project command against source alone.

~~~sh
vepo run task --virtual --no-capture -- /usr/bin/python3 -IB -m unittest discover
~~~

Equivalent `vepo_run` arguments over MCP are

~~~json
{"delta":"task","virtual":true,"capture":false,"command":["/usr/bin/python3","-IB","-m","unittest","discover"]}
~~~

Select a named Delta, full saved ID or draft name with its exact `--draft-token` (`draft_token` in MCP). A token requires virtual execution or an installation. Use `--readonly` or MCP `readonly_paths` to protect paths. Leave the backend on auto and disable capture. Choose a target without an active lease. Virtual diagnostics refuse configured setup commands, mount and teardown hooks, services, writable dependencies, environment templates and synced files.

Source-only commands use system tools under /usr with PATH set to `/usr/bin:/bin`. They need no pnpm project or `VEPO_PNPM_TOOLS`. Vepo imports no host dependency tree. Supplying `--installation` or MCP `installation`, with or without the virtual flag, requires the exact prepared image below. Neither mode fetches dependencies during execution. Missing FUSE, unsupported platforms, mismatched installations and cancellation never trigger a native retry.

Each command gets a fresh /work mount and isolated network. Child stdout and stderr are limited to 1 MiB each. Check the exit status, exact Delta and retirement receipt. The CLI prints the attempt ID and retirement status to stderr. MCP includes them in `receipt`. A changed named selection or stale draft token invalidates the diagnostic. A result for a saved ID covers only that revision, even if a named Delta has since advanced. [Live checks](INTERFACE_SPEC.md#live-diagnostics) use this same isolation for every attempt. Each session reads host configuration once at startup. Restart to pick up changes, including new read-only paths. Generated files disappear on retirement, so keep dependent build and test commands together.

## Frozen pnpm diagnostics on Linux

Git supplies the base files, the selected revision supplies edits and a verified pnpm installation supplies dependencies in the same private `/work` mount.

### Requirements

In addition to the [virtual diagnostic requirements](#virtual-diagnostics-on-linux), set `VEPO_PNPM_TOOLS` to an absolute directory containing trusted standalone executables named `node` and `pnpm`. Keep those executables stable. The initial trial used Node 26.15.0 and pnpm 12.8.1. The root packageManager must pin that installation's pnpm version. Corepack shims, interactive terminals, Git operations inside the mount, credentials, services, setup hooks and automatic native fallback are outside this path.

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

The last 256 completed diagnostics are recorded in the store's virtual_diagnostics table. The transaction checks the selected Delta or draft token again. A command that exits zero on an obsolete revision still returns an error. Receipts contain identity and output digests. They never authorize publication. Verify the final integrated candidate separately. Omitting both the virtual flag and the installation preserves ordinary run behavior.

To cancel a virtual diagnostic or live session over MCP, send a `notifications/cancelled` notification with the original `requestId` on the same connection. The server checks cancellation before launching the command, while waiting, and after retirement before accepting a result. Cancellation stops dispatch and triggers child cleanup. A late notification cannot revoke an already completed result or erase a recorded receipt. A normal stdin EOF lets outstanding calls finish. See [stdio framing and disconnects](INTERFACE_SPEC.md#stdio-framing-and-disconnects).

### Shared Barry SDK builds

On Linux, prepare the agent gateway and its workspace dependencies once for the group. Each agent can use the same installation ID on a different saved Delta.

~~~sh
installation=$(vepo prepare-pnpm task --filter @barry-rocks/agent-gateway-bag) || exit 1
vepo run task --installation "$installation" --no-capture --sdk-build -- \
  pnpm --dir engine/agent-gateway typecheck
vepo run task --installation "$installation" --no-capture --sdk-build -- \
  pnpm --dir engine/agent-gateway run test src/bag-egress-installation.test.ts
~~~

MCP `vepo_run` accepts `sdk_build: true` alongside `installation` and `capture: false` on a saved revision. Each `vepo live` or `vepo_live` check can opt in with the same `sdk_build` and `installation` fields. A change in SDK policy supersedes the previous check. Explicit artifact batches already select their producer and reject this option. All these runs produce diagnostics only.

The CLI flag requests a trusted deterministic `node sdk/scripts/build.mjs` producer with one output directory, `sdk/dist`. Vepo mounts it read-only in each consumer. Other writes stay private. The producer and each consumer run in separate disposable FUSE mounts. An existing output path, a draft, a stale named revision or a changed installation input prevents a successful diagnostic. Prepare again for manifest, workspace or lockfile changes. The gateway check covers that package. Barry's repository-wide build, review, preflight and release requirements still apply.

The stderr receipt gives the selected Delta, base, installation, attempt, command time in microseconds, exit status, producer Delta, build digest and reuse decision. An exact ID remains pinned. Check the current head before counting a result for a moving task. The command time excludes the SDK build and mount setup. A failed producer stops execution before the consumer.

Builds are cached per installation in `.vepo/sdk-builds/<installation ID>/`. The directory holds several build variants at once: `blobs/` (sealed outputs by digest), `records/` and `traces/` (which inputs select which output) and `inflight/` (lock files). A cache hit reads without taking a lock. On a miss, builders of the same variant coordinate with a file lock under `inflight/`. Vepo seals a successful producer after retirement, checks cancellation and publishes the new record. Readers validate checksums and decode a private copy. A damaged record or blob is treated as a miss and the build runs again. A single-file entry left by an older version is discarded the same way.

The key covers the Git base, installation, producer command, read-only policy, SDK edits and observed source inputs. The filesystem records failed lookups and enumerations. A root listing makes additions and deletions anywhere relevant. An existing regular file outside the SDK can change without invalidating a build if the build never looked up that file and its mode stays unchanged. These checks assume deterministic behavior based on workspace contents and a stable trusted host, tool directory and local store. Time, inode numbers, random data, host files and external services are outside this contract. For such builds omit `--sdk-build` and run a fresh build and check together in one command. No native retry occurs.

## Reproduce the Linux diagnostics

Use the reviewed revision on a fresh disposable host meeting the requirements above, with Git, a Rust toolchain and `/usr/bin/python3` including the `sqlite3` module for read-only journal inspection. From the repository root in Bash, keep the logs outside the checkout. The ignored tests exercise actual mounts. Confirm both source and live suites ran tests and passed. A suite with zero executed tests provides no Linux evidence.

~~~bash
set -euo pipefail
logs=$(mktemp -d)
echo "$logs"
cargo test --locked --workspace virtual_source -- --nocapture 2>&1 | tee "$logs/routing.log"
cargo test --locked -p vepo-cli --test virtual_source -- --ignored --nocapture 2>&1 | tee "$logs/source.log"
cargo test --locked -p vepo-cli --test virtual_source_live -- --ignored --nocapture 2>&1 | tee "$logs/live.log"
~~~

Separately, on a disposable Linux host **without** /dev/fuse, check that no child runs. Require a test to run and inspect its output.

~~~bash
set -euo pipefail
log=$(mktemp)
echo "$log"
VEPO_TEST_NO_FUSE=1 cargo test --locked -p vepo-cli --test virtual_source_refusal virtual_source_requires_fuse -- --nocapture 2>&1 | tee "$log"
~~~

The source test exercises CLI and MCP, passing and failing sibling imports, private writes and the durable receipt. The live tests hold commands on private mounts to check fresh execution after a reversal, SIGINT, MCP cancellation and broken output. In `virtual_source_live_mcp_disconnect_retires_without_next_request`, a client closes the response pipe before any reply. The test checks cleanup with stdin still open and after EOF. The missing-FUSE control runs separately because the positive tests require that device.

### Reproduce the Linux pnpm acceptance check

Back on the FUSE-enabled disposable Linux x86-64 host with glibc, curl, sha256sum and tar, run the following from the repository root. The installer downloads standalone binaries into a fresh directory and verifies both archive digests. Dependencies come from the public registry using the [fixture lockfile](../scripts/virtual-pnpm/fixture/pnpm-lock.yaml).

~~~bash
set -euo pipefail
logs=$(mktemp -d)
echo "$logs"
cargo build --locked --bin vepo
tmp=$(mktemp -d)
export VEPO_PNPM_TOOLS="$tmp/tools"
bash scripts/virtual-pnpm/install-tools.sh "$VEPO_PNPM_TOOLS"
python3 -IB scripts/virtual-pnpm/check.py "$PWD/target/debug/vepo" 2>&1 | tee "$logs/frozen.log"
python3 -IB scripts/virtual-pnpm/live.py "$PWD/target/debug/vepo" 2>&1 | tee "$logs/packages.log"
rm -r "$VEPO_PNPM_TOOLS"
rmdir "$tmp"
~~~

The [live test](../scripts/virtual-pnpm/live.py) checks producer and consumer compatibility, a deliberate break and repair, runtime and declaration identity and private outputs. Check the logs for the exact input IDs, the expected consumer failure in generation 2, a successful repair in generation 3, a stale generation 1 result, one uninterrupted independent task and the rejected installation.

The [one-shot test](../scripts/virtual-pnpm/check.py) holds an MCP build open while the CLI repairs a type error and builds the conflicting revision. It checks runtime values, resolved declaration paths and types, Vitest results and private outputs. It repeats the build against the same revision in two simultaneous attempts. A failed retirement preserves the temporary repository for diagnosis.

### Optional Linux session tool pin

Set `VEPO_PIN_PNPM_TOOLS=1` when starting a trusted long-lived Vepo MCP or live process. The first frozen installation check authenticates executable Node and pnpm bytes against the installation record and retains a single immutable pair in memory. Each attempt binds those bytes read-only at /tools through its own FUSE volume outside /work. A successful diagnostic receipt includes `tools_pinned: true`. Pinned SDK builds use a separate cache, `.vepo/sdk-builds-pinned/`. Preparation always checks the live tools.

The pair is limited to 256 MiB per executable plus per-attempt filesystem overhead. The process keeps executing the original bytes even after an in-place change or permission revocation. Paths must still resolve. A different resolved path or expected digest requires a new process. Restart the process to pick up upgrades or revoke access. Run with the variable unset or zero for ordinary live-path validation. A one-shot CLI process cannot share its pin with another process.

This option covers these two binaries only. Use trusted stable host libraries, configuration, package store and system programs. Diagnostics remain unsuitable as publication evidence. The opt-in requires executable FUSE mounts and bubblewrap. A failed pin or mount fails the attempt.
