# Repeat the tree outage after the peer-dependent restoration

The prior exact revision `ad13f0d8d983c40d80612f1b708c9aa2a88bd46ad3ce31e1c9425ec911fc1ad0` reproduced all eight test lanes. The same-repository live peer's 95-byte root had 4,623,035 bytes of capacity. With one failed read and restoration, the original view gained a cached descendant only while that peer stayed live. The dropped-peer and separate-repository controls still performed two acquisitions on repeated late reads.

Extend the fixture after its existing restored reads. Temporarily withhold the exact late tree again while its executable blob remains. The shared-live view should return the exact blob and mode with one attempted and acquired object. Both controls should name the exact unavailable tree and record one attempt and zero acquisitions. Leave the cached early leaf readable in all three lanes. Restore the tree and read the exact late bytes and mode from a fresh independent repository handle in a stable source state.

Keep the peer's lifetime unchanged through the second hold. This checks the native leaf result under a repeated outage. Stop after a narrow configured check and independent review. No new cloud reservation.
