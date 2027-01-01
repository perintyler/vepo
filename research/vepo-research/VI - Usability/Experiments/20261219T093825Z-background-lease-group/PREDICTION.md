# Background lease lifetime at the launcher process-group boundary

An earlier private Slot lost its lease between creation and checkpoint. The root cause of that historical incident was unobserved. Upstream starts the background lease via Command::spawn without the process-group separation used for other background Vepo processes. Predict that a process-group hangup of a private launcher will also terminate its lease, leaving pending disk bytes outside the saved ref.

The fixture owns the new launcher process group and its remote-free Git repository. It sends one SIGHUP to that group while the launcher is alive, observes lease reachability without named reads, and keeps any other process group out of the signal. A candidate should keep the lease available for explicit sync and immutable readback. No historical lease or research Slot participates.
