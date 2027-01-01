# Global layout, growth and the cost of changing identifiers

F467–470. At n=3k+2≥5 uniform three-file additions followed by one further change to two files of the last event, the best fixed disjoint pair layout uses exactly five more verification reads than the sum of the separate two-batch window lower bounds minimized over group supports. This holds with exact counts already paid, charging each window's conditional worst case. Triangle compatibility is a genuine global obstruction. At six mixed groups, two disjoint triangles are necessary as well as sufficient to attain ten reads. F468 corrected.py. The support classification uses circular cuts and compression to a finite base through 29.

F471. The optimal sums including the correction alone are 5n(2n+1)/3+4 at residue zero, (10n²+16n−8)/3 at residue one and (10n²+21n−22)/3+4 at residue two, for n≥3. Earlier windows refer to present layout applied retrospectively. No throughput claim.

F472–473. Holding endpoint ownership fixed across the seven-to-nine sequence costs at least thirteen moves via eight. Permitting new record names at each arrival makes the per-step maximum overlap assignments simultaneously optimal. On the chosen layouts a bounded suffix rule then needs four moves and five moves. Pair retention is a secondary optimization using the same canonical ports.

F474. revision_layout.py combines the rolling assignment, record materialization, and verification logic. Amortized constant planning work per append, up to five old files changing owners and at most fifteen pair additions plus deletions. Snapshot, plan and decode are linear. No hooks or persistent update machinery. 396 direct Python tests and guide passed, 160 syntax paths clean, configured Rust formatting only with Cargo.lock warning.

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. verify-through474.py --recent checked F08–474 freezes, 993 ledger rows, 239 immutable paths plus prior F444, nine recent replays within 1221256 allowance. Prior scope, resource and correction notes persist.
