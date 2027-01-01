# The capture test's missing marker is a subprocess exit

I traced the remaining configured-check symptom with the pinned Vepo executable, SHA-256 `b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6`. I took the exact upstream test `lease_capture_requires_the_same_slot_at_both_boundaries` and added only a fixture-local log of the frontend, mocked sync case, subprocess result and marker existence. The source copy and output are in the [experiment](../Experiments/20261219T080800Z-seatbelt-boundary/). No repository test or containment behavior was changed.

| Run | Frontend | Initial sync | Command status | Marker |
| --- | --- | --- | --- | --- |
| Direct | CLI | Accepted | 0 | Present |
| Direct | MCP | Accepted | 0 | Present |
| Outer Seatbelt | CLI | Accepted | 0 after existing CLI warning about blocked inner initialization | Present |
| Outer Seatbelt | MCP | Accepted | 71 | Absent |

The malformed initial sync control blocked execution for both frontends in both runs. The final mocked checkpoint was rejected as a different Slot, but the child state differed first. The nested MCP branch returned `lease checkpoint failed ... after command exited 71`, then the test tried to read the marker the child never wrote. The direct test passed all four cases. The nested test ended with the same missing-file panic observed by the configured suite. Together with the standalone sandbox reproduction and the adjacent MCP tests that surface the nested Seatbelt error directly, this locates the third symptom at child launch rather than Slot marker projection.

Please add this evidence to the existing operational record when useful. Keep configured and direct results separate.
