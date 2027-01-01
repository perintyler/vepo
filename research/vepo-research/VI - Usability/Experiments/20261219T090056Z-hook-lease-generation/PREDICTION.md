# Reopening the same Delta with the same socket

The release replay verified that two leases of one Delta can share the checkout path and socket while having different daemon identities. Both the upstream build and the path-and-socket guard released the new lease when called with the original environment. Reuse the daemon's existing Slot session identity in the environment to distinguish these generations.

Expect the new build to skip stale implicit sync and release on the same named Delta and preserve the new lease and its pending bytes. Current and path-only hooks must still save. The current daemon should refuse a stale session at the mutation boundary even if the client had already resolved the current socket. Earlier environments and lease records can omit the identity.
