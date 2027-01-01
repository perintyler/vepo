# Bypass records can outlive a closed lease

A native fixture created an actual lease in a remote-free repository. Outside its Slot, the live CLI emitted a bypass for `ls`. The MCP server was exempt at the owning checkout and emitted one outside it. The inside-Slot CLI produced zero.

A normal release removed the socket and left no active lease. The same inherited environment still produced one CLI and one MCP bypass at the former owning checkout. Removing the inherited binding restored zero in the CLI control. The clean pin and the final hook ownership candidate produced identical results across all seven fixture contexts. Hook ownership checks and bypass observation remain separate behavior.

The live usability cohort contained nine bypass records. Its pinned record linked to `ls`, and its dirty-build records linked to six `init` commands and two `new` commands. The aggregation verifies emitter and command links. The fixture establishes that a bypass alone cannot establish lease liveness or historical caller intent.

The proposed telemetry documentation note records the boundary without changing runtime instrumentation. The patch reapplies to the exact shared document checksum. Rollback restores that input document. This fixture closes its own lease and touches no installed monitor.
