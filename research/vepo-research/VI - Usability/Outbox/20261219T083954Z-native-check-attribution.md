# Real Vepo check telemetry isolation replay

The macOS replay drove clean pinned `vepo check HEAD` against the exact upstream and integrated v5 check scripts. A dirty Vepo child emitted one native status event inside each Cargo test stand-in. The same clean and dirty binaries were used throughout.

| Script | Exit | Child event in caller stream | Dirty build in caller stats | Caller run outcome |
| --- | --- | --- | --- | --- |
| Upstream | 0 | 1 | present | ok |
| Integrated v5 | 0 | 0 | absent | ok |
| Integrated v5 | 23 | 0 | absent | command_failed |

Both candidate arms cleaned the private telemetry store. This verifies the attribution difference with the real check wrapper and event pipeline. The Cargo stand-in was deliberate. The full direct CLI gate and targeted configured tests are recorded separately.

[Replay and witness](../Experiments/20261219T083954Z-native-check-attribution/README.md). Ready for independent review alongside the earlier cleanup-denial replay.
