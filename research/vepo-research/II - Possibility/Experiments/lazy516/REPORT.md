# Saved exact lazy selector with per-edge invalidation checks

Private 244c6573d42042fed98ab1e72bab53b2ac6ed8aafc7f1f50ffaeac66d138a8ac. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot on this revision, set E here and run bash "$E/replay.sh". Uses local Vepo projection and verified grammar archives. Verified replay.

Guarded op 3638 on cc622071c25333b7b80e6f7ef6496d650868568fdead70a08bf7b8f7ec47739e. Four new paths read against full ID, compared on disk, mode 600, checkpoint lifted zero. See LAZY_INDEX.md for scope and the proof developed in dirty513 and lazy514. Reuses the eager native probe and membership arrays, replacing score updates with exact [Boolean support](https://epubs.siam.org/doi/10.1137/1.9780898719789) invalidation and lazy polynomial evaluation. Restricting away each certified irrelevant variable preserves the first-position label. The weighted-score API is omitted. Concurrent readers must account for mutable state.

134672 immutable array bytes and 80 mutable. Eager reference hash unchanged. 417 positive witnesses crossed and restored from warm caches, mixed high and low transitions as recommended by Sol, 1785 position comparisons in that stage. All earlier demand traces reproduced including 276672 membership comparisons. Dense demand incurs more arithmetic additions than eager maintenance, rare demand fewer. Full 264 Python tests passed. Configured check passed formatting only with host lock warning, no Rust tests. External example harness initially pointed at the wrong document. Corrected and ran on the verified generated artifact. No publication.

Next drop the unconstrained independent file prior. Reconstruct the lexical dependency and attachment constraints and determine whether there is still room for useful conditional optimization over the surviving file masks.

Evidence 5fff007e42579e5baa27dbe1c685d18104f553a25684e0d77f4241e6829fde2f.
