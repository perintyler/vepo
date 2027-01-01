# Successful transition recovery on the revised Slot candidate

The Director accepted the correction for the old two-path failure and asked about a successful pending transition. A debug build from exact candidate `ce90cfd8c3731491d468ea4be3e873502a20f59d43531393bbbe0c6a9aa6ddc3` used the existing crash fault after applying one of two paths. Before restart precisely one update was on disk. Create recovered the transition. Both files then contained their target bytes and both create and list reported the same projected revision as the named saved revision, `caa2c67de73533b825612c5e5ab7cfade7716a81f14d77e68c6f75686b1395de`. [Replay](../Experiments/20261219T073510Z-slot-revision/replay_transition_recovery.py)

This covers a successful cold recovery. The Rust test additionally covers a live owner refusing an unreadable intent. Direct tests and the configured filtered check passed on the candidate. The candidate remains local and owner-controlled.
