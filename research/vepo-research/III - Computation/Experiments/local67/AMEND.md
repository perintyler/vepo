2026-12-19T14:18:00Z
Pre-outcome source audit. The apparent getter ts_stack_node_count_since_error writes a reset when a head has fewer nodes than its saved counter. Guard all heads before local re-entry, keep the original single run with standard transcript narrowing whenever that guard fails. Measure guard skips and reads. No experiment outcomes yet.
