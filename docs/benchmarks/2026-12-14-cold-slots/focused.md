# Focused workflow proof

One discarded warmup and five interleaved samples per tool. Each cell reports median milliseconds and the median change in used space in decimal MB. A dash means the fixture has no sparse cone. Negative and zero changes are unresolved because other activity and delayed allocation can overwhelm the disk counter. These are different runs from the lifecycle comparison.

The kernel open cases ran with all tools on [Mac](apfs/kernel-open.md) and [Linux](btrfs/kernel-open.json). The remaining cases below used `--slot-focus` to skip full worktrees, Worktrunk and jj before setup. The edit control in a single checkout and all requested sparse, clove and vepo rows remain interleaved. The clove image is prepared before timing.

## Starting a line of work and recording an edit

| Host and fixture | Single checkout | Sparse | clove | Delta without directory |
|---|---:|---:|---:|---:|
| [Mac kernel](apfs/focus-linux.json) | 622.2 / -0.6 | 1108.5 / 25.0 | 2825.2 / 6.3 | 83.9 / -0.1 |
| [Mac Vue](apfs/focus-edit-vue.json) | 62.0 / -0.1 | — | 385.9 / 0.0 | 29.4 / 0.0 |
| [VM kernel](btrfs/focus-linux.json) | 109.5 / 0.0 | 271.5 / 0.0 | 777.2 / 0.0 | 5.0 / 0.0 |
| [VM Vue](btrfs/focus-vue.json) | 13.6 / 0.0 | — | 149.8 / 0.0 | 10.6 / 0.0 |

## Opening Vue with dependencies

| Host and count | clove | Cold native | Warm native | Opt-in, native fallback | Delta only |
|---|---:|---:|---:|---:|---:|
| [Mac, 1](apfs/focus-vue.json) | 371.9 / -0.4 | 431.6 / -0.3 | 233.7 / -0.9 | 443.2 / 0.3 | 15.9 / 0.0 |
| [Mac, 4](apfs/focus-vue.json) | 2778.1 / 0.9 | 1638.1 / -1.2 | 899.3 / -2.6 | 1613.4 / 0.9 | 51.5 / -0.1 |
| [VM, 1](btrfs/focus-vue.json) | 46.4 / 0.0 | 38.7 / 0.0 | 15.9 / 0.0 | 47.0 / 0.0 | 1.8 / 0.0 |
| [VM, 4](btrfs/focus-vue.json) | 177.3 / 0.0 | 182.0 / 0.0 | 64.6 / 0.0 | 196.8 / 0.0 | 5.8 / 0.0 |

On the Mac, clove opened one directory faster than native cold, while native cold won for four. The VM showed the opposite order. No sparse row exists for Vue. The cold and warm timings vary with load, so these runs do not establish a before-and-after regression bound. The 1,000-file kernel subsets are scaling probes. This run did not remeasure requests.

Vue has 705 tracked files. Both systems used upstream `c38f697`. The Mac fixture includes the suite’s installer-generated lockfile commit `3a88522`. Compare within each host. The dependency-bearing project takes the existing native path for both cold rows. The experimental row also clears its index and dependency caches. Projected directories must pass the Vitest smoke check. The first Mac attempt failed in clove setup because the default Corepack could not verify a package-manager signature. The successful retry used `/opt/homebrew/bin` first on PATH to select the installed pnpm and resolve the pinned 12.25.1 release. No signature checks were disabled. A busy clove image then blocked the Mac start-edit setup. That setup failure remains in the Mac open data with the local scratch path abbreviated. Only start-edit was rerun in its own output directory.

The kernel fixture was identical on both platforms. Commands for each host followed the initial open run and used fresh output paths. The VM also supplied its private fixture directory with `--cache`.

```sh
export VEPO_BENCH_LAZY_SLOT=1
python3 scripts/git_workflow_bench.py --vepo target/release/vepo --slot-focus --repos linux --scenarios start-edit --iterations 5 --out focus-linux
python3 scripts/git_workflow_bench.py --vepo target/release/vepo --slot-focus --repos vue --scenarios open1,open4,start-edit --iterations 5 --out focus-vue
```
