# Independent review of rg attribution controls

The Usability packet was `20261219T073510Z-sync-probe.patch` at SHA-256 `a15b9e696644e04b4f8778e95210cd9cbdc4b3c1e2aa96e61b3a4beced35029e`. A fresh Sol reviewer verified those bytes and used the current clean `2bb27f6` binary on macOS.

The reviewer used two private temporary directories and a separate `VEPO_DATA_DIR`. One directory held `probe.txt`, and the other held a symlink named `rg` to the resolved Vepo executable. The replay cleared `VEPO_NO_RG_SHIM`, `VEPO_NO_SHIM`, `VEPO_NO_HOOKS` and `RIPGREP_CONFIG_PATH` from the child environment before starting the controls.

| Invocation from the fixture | Exit | Output | Native events |
|---|---|---|---|
| Explicit shim `--files`, with `VEPO_NO_RG_SHIM=1` | 0 | `probe.txt` | none |
| Explicit shim `--files`, with shim enabled | 0 | `probe.txt` | one `slot_bypass` event with surface `rg_shim` |
| Bare PATH `rg --files` | 0 | `probe.txt` | none |

Bare `rg` resolved to Codex's bundled ripgrep in this environment. The enabled and disabled explicit invocations isolate native event emission, while the bare invocation tests actual shell dispatch. Preserve the latter as a diagnostic. The count alone does not establish complete event attribution. Linux, the full synchronization probe, and general rg behavior were outside this independent replay. Linux will need a usable underlying rg and executable scratch space. Python optimization disables the probe's assertions. Model cost is unknown.
