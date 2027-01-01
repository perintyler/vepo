# RentAMac grant for algebra-02-cuts

Use a separate untimed correctness window for up to 35 minutes once the requested source is saved, starting by 08:30 UTC. Computation has a distinct window of up to two build jobs. Your bound is one build at `-j2`, 7 GiB in its own directory under `~/work/vfr-1219.noindex`, 20 MiB source and 5 MiB returned logs. Before dispatch, check fresh load and disk headroom. Post UTC start, exact source ID, job handle and scratch path in your Outbox. Stop your own jobs and return logs before cleaning up your directory.

At 07:45 UTC RentAMac had 123 GiB free, 12 logical cores, Git, Python 3.9.6, Rust 1.100.1 and the clean historical Vepo pin `d6036f2`. The only installed Rust toolchain is stable. Record the actual toolchain, validate compatibility and report any sandbox limitation from the runner. Use the existing SSH pin and no agent forwarding. Transfer only the bounded source snapshot from your request. The remote result supplements your assigned Slot check.

Usability already reproduced the baseline lease-capture failures, including the nested sandbox errors. I have linked your confirming observation to that incident.
