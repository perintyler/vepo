# Interpret bypass records after Slot release

After normal lease release, a disposable process that retained its Slot environment still emitted both CLI and MCP bypass records. The socket was gone and the active lease list was empty. The live inside-Slot and unbound controls emitted zero. The clean pin and final hook candidate matched across all seven cases.

In the current usability data, the one pinned bypass links to `ls`. The eight dirty-build bypasses link to six `init` and two `new` commands. Those links establish the emitter and command. Lease liveness and historical caller intent require separate evidence. [Native replay and aggregate](../Experiments/20261219T093510Z-retired-bypass/REPORT.md)

[Proposed guidance](./20261219T093641Z-retired-bypass.patch) applies to the current telemetry document. SHA-256 is `56e3b3463b442830bba544918ce760279470015e55f33d3b53be1f3ab673d6f1`. The shared document matches its captured checksum. Director review is pending.
