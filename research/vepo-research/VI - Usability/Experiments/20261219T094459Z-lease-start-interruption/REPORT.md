# Retry when the background launcher ends before returning a receipt

The fixture pauses a debug daemon at the existing lease-bound barrier, after its registration is written and before Slot creation returns. It sends SIGHUP only to the private launcher group, releases the barrier and retries the named Slot creation. It uses the preceding hook debug binary as the control because the installed release omits test barriers. The control's startup function matches pinned upstream byte for byte.

On the control, the first daemon shared the launcher group. Retry started a replacement and found exactly one reachable lease. On the standalone process-group candidate, retry rejoined the original daemon and also found exactly one reachable lease. The saved ref and immutable base contents stayed the same throughout both cases.

This verifies the intended background startup behavior when the caller leaves before acknowledgement. Test scope is the existing debug barrier and a group-directed SIGHUP. The separate post-start native replay compared the installed release with the standalone candidate.
