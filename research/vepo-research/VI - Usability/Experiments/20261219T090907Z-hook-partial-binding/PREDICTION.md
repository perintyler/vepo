# Retired hooks with a surviving lease locator

Two native control replays showed a retired hook could capture and release a renewed lease when either the Slot directory or lease socket was absent, despite the old daemon session identity being present. The same Delta and physical checkout were reopened.

With the candidate, a matching inherited directory or socket is enough to use the daemon session identity. Predict that both partial retired contexts leave the ref, pending bytes and live lease intact. Current partial contexts still sync and release. If neither inherited path matches, ambient session identity cannot establish the source of the hook. Preserve the documented path-only compatibility and the existing complete-binding behavior against older daemons.
