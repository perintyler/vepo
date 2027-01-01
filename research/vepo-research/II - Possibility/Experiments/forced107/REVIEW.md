Fresh Sol forced107. One proof unknown cost. Asked about forced residual parity and unsound shortcuts.

The covering argument is sound once the main entry is forced. A second entry covers every root missed by the main entry exactly when it agrees with the query on the union U of those roots’ query read sets. This follows by induction on each deterministic adaptive trace.

The unsound shortcut is applying the query’s main-trace completion rule to every candidate in the cube e|U=q|U. A candidate can differ outside U, take a different branch, and read a bit that the query’s main trace leaves unread.

For a two-bit counterexample, let the main root read x and read z only if x=1. Its dictionary is {00,10,11}, with unread z completed to zero. For query 01, the main root forces 00, and a root reading z is missed, so U={z}. The completion rule z=0 clashes with the query on its main trace, yet 11 agrees on U. Two entries suffice.

A valid parity certificate must hold for every candidate trace compatible with the fixed U values, allowing always-read bits outside U to vary. This audit establishes no bound on the cost of obtaining such a certificate.
