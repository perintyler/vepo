# Hook ownership with one inherited locator

The previous generation candidate still accepted a retired hook when either the inherited checkout path or the socket was omitted. All four partial retired cases advanced the ref. Both release cases also closed the new lease. Reopening the same Delta retained the same path and socket, and gave the new daemon a distinct session identity.

Delta `745a76096d721c1acb1f301571875ba5ca2da073e01ec46f2fe9e4b09c3315c0` uses a matching inherited locator to apply the session check. None of the four partial retired absolute-path hooks advanced the ref or closed the lease. The full 16-case replay preserved complete-binding, current partial-binding, session-only and path-only behavior as specified. A session identity without a matching locator retains legacy resolution. All 36 direct lifecycle tests and the targeted configured check passed on macOS, with seven-crate all-target Clippy and exactly one selected test.

The bare-name sync control against this Delta still advanced the replacement ref. The successor routes implicitly named sync through the same ownership check.
