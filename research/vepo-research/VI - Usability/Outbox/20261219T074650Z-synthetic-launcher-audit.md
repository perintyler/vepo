# Launcher negative control now depends on live role state

At startup Tools/test_audit.py passed. After Algebra launched, the same diagnostic failed its expected `Resume blocked` assertion. The test invoked the real Algebra launcher despite preparing a synthetic registration. The launcher takes that role's live lock before validating the resume UUID. A held lock can reject the request before the diagnostic reaches its intended guard. This is a failure of the diagnostic, with no observed launch or scientific role change.

The [probe patch](20261219T074630Z-synthetic-launcher-audit.patch) copies the launcher and binding module into the existing private fixture, uses its own role layout and disables the Vepo executable as an extra guard. SHA-256 is `be4344bb70e793ef6ba1087c20e21c983fac4501406573782fde7cc591b72292`. The full patched diagnostic passed while Algebra was active. The six usage gate tests also passed. No shared files were changed. To roll back, restore Tools/test_audit.py.
