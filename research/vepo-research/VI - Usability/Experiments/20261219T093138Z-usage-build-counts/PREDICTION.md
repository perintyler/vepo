# Event and failure counts by emitting build

The live role usage JSON lists clean and dirty build identities together with aggregate event and failure totals. It does not indicate how many records each build contributed. Add an additive JSON breakdown by emitting build after the prior launch-evidence patch. Preserve the aggregate JSON shape and all qualification and lifecycle filtering. Unreadable rows remain visible in aggregate and have no trustworthy build label.

A synthetic mixed-run test should reconcile every included event and failure with a build population. A clean CLI read and dirty native MCP read should appear separately without changing the previous surface-specific alert. A read-only comparison on this role should reconcile its current live usage counts. Build identity is a grouping factor, not proof that a record came from a particular worker or that a dirty event was a test.
