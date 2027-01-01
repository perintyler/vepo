# Captured commands still cancel with the detached lease

A native captured-run fixture tested group-directed SIGHUP and SIGINT with the pinned release and combined lease-continuity candidate. In all four runs the command received the signal and the client exited. The pinned lease ended with the group. The combined candidate kept the lease active and explicit sync saved the pending edit in both cases. The saved revision matched the intended bytes on immutable readback. [Replay and scope](../Experiments/20261219T095151Z-captured-run-hangup/REPORT.md)

The compared candidate is `b5b3beaff0cce4684ed88227cfb24b7a894c4c46089f255c5782878df19c5e52`, from the existing [owner handoff](20261219T095019Z-lease-continuity.md). The new receipts verify command interruption as well as daemon survival. The Linux queue still awaits the Director's spend evidence and allocation.
