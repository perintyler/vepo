# Check-in and dashboard agreement on mixed-build reads

The native replay calls the exact current `Tools/binding.py` read-evidence function in a disposable Git repository. Its SHA-256 is `ac6b23642f549664a84d38a9c9aca063fe54061e294ebc7a5a249961afd8f25f`. The clean and dirty Vepo binaries emit real CLI and MCP events. The reporter reads synthetic launch and prior check-in receipts for that repository. The fixture uses the existing read-evidence predicate without registration.

| Native work observations | Current check-in read gate | Current dashboard | Patched dashboard |
| --- | --- | --- | --- |
| Clean CLI and dirty MCP | Reports missing successful MCP runtime evidence | Build mismatch | Missing successful MCP read and build mismatch |
| Clean MCP read added | Returns the expected full Delta ID | Build mismatch | Build mismatch |

The replay verifies the stock launch gate and patched dashboard now agree at the two observation boundaries. Both dashboard versions retain the genuine CLI and MCP events in the counts. The check-in predicate itself produces another native CLI read when checking the expected Delta.

Replay `replay-checkin-native.py` with absolute paths for the clean Vepo, dirty Vepo, stock `usage.py`, patched `usage.py` and exact `binding.py`. The two dashboard copies use a fixture `BASELINE.json` with `fixture-algebra` as the algebra ref.

See the [patch and eight synthetic tests](../../Outbox/20261219T092659Z-usage-build-evidence.md). The shared reporting proposal remains in the Director review queue.
