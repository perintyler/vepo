# Qualify usage read evidence with the launch build

The live check-in code in `Tools/binding.py` requires successful CLI and MCP reads from the launch build. The usage dashboard had a separate predicate for the two read surfaces. It accepted successful events from any build when their available role and revision labels matched. It still showed a generic build mismatch, but omitted the alert for whichever pinned read was missing.

Five baseline assertions failed. Both CLI and MCP reads from dirty and unknown builds masked the respective missing surface, and a malformed string value for the dirty flag was accepted as evidence. The proposed patch validates build stamps and requires an exact launch-build identity for read evidence. Valid mixed events still contribute to counts, build labels and the generic mismatch alert.

A separate native fixture generated one clean CLI read and one dirty MCP read on the same saved revision. The baseline showed only build mismatch. The candidate also reported the missing successful MCP revision read, with identical counts. Adding a clean MCP read cleared the surface alert and retained the build mismatch. Read-only comparison against this role's live observations produced identical counts and alerts because both pinned reads already exist.

All eight synthetic test methods passed after the patch. The patch reapplied byte for byte to the captured inputs. Both shared Tools files still match their input checksums. The disposable Python verification was performed with Python 3.13. No installed tool, shared dashboard or launch gate was edited.

The surface check still uses optional role and revision labels when present. Build matching verifies the build identity of a native event. It does not add a new source of revision metadata to events lacking it.

## Replay

Copy `Tools/usage.py` and its tests into a private directory layout with `BASELINE.json` at the root. Use fixture ref values `fixture-algebra` and `fixture-director` for the two program roles. Apply the patch only in the candidate copy. Run `python3.13 -B -m unittest discover -s Tools -p test_usage_gates.py` from the private root. The native replay takes clean Vepo, dirty Vepo, baseline `Tools/usage.py` and candidate `Tools/usage.py` paths. It creates its own Git repository and telemetry files outside the Slot pool.

Roll back by restoring the two Python inputs identified in `shared-inputs.sha256`.
