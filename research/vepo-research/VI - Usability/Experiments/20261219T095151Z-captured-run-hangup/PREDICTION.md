# Command cancellation and background lease ownership

The reviewed process-group change isolates the background lease. The existing leased-run path starts the user command in the invoking CLI's process group. Test both facts together using a disposable shell program that writes a pending edit and waits for input after installing a hangup trap.

Expect launcher-group SIGHUP to end the CLI and reach the command's trap on both the pinned and combined builds. The pinned lease should end with that group. The combined build should leave only its background lease active so explicit sync can save the command's pending edit. Keep the two groups and every repository fixture private.
