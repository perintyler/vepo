# Interrupting a captured run while keeping its lease

A private launcher started a real background lease, then became the foreground client for `vepo run`. The sandboxed shell wrote a pending edit, installed a trap and waited for input. Before delivering a launcher-group signal, the fixture checked the running command's process group, the pending bytes and the saved ref.

| Launcher-group signal | Clean pin | Combined candidate |
| --- | --- | --- |
| SIGHUP | Command trap ran and client exited. Lease ended. | Command trap ran and client exited. Lease stayed active. |
| SIGINT | Command trap ran and client exited. Lease ended. | Command trap ran and client exited. Lease stayed active. |

The pending bytes and original ref survived both signals on both builds. On the combined build, explicit sync then saved the edit. The fixture read the exact bytes by returned immutable revision in both cases. Autosave was disabled so the checkpoint was attributable to the explicit sync. The shell and its client shared the private launcher group throughout the test. The candidate's daemon belonged to its own group. These results cover signals directed to the tested launcher group.

The clean CLI reported `2bb27f6` and had SHA-256 `b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6`. The combined binary was built from `b5b3beaff0cce4684ed88227cfb24b7a894c4c46089f255c5782878df19c5e52` and had SHA-256 `1d2e4969eb5426a56501e8dfcda5ddb9f7770c75a9a99afaaeace5e79031bb0a`. The replay runs entirely in a remote-free temporary Git repository with private telemetry.

    python3.13 -B replay.py /path/to/vepo SIGHUP
    python3.13 -B replay.py /path/to/vepo SIGINT

This adds native captured-run evidence to the [combined candidate handoff](../../Outbox/20261219T095019Z-lease-continuity.md). The foreground lease control and debug-barrier startup comparison remain separate fixtures.
