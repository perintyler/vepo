# First pilot results

16 December 2026 UTC · [Open the interactive review](../2026-12-16-behavior-pilot/review.html) · [Findings](../2026-12-16-behavior-pilot/README.md) · [Reproduction](../2026-12-16-behavior-pilot/REPLAY.md)

**Keep review by example as an optional script.** Git and Vepo produced identical observations and proposed test outcomes across 16 real candidate views on two codebases. Neither AI proxy reviewer preferred one method. A human maintainer trial is still open.

The strongest result came from checking the base. Two upstream hash tests passed with both Packaging fixes. Removing the hash fix broke them, but validation alone behaved just like the base. That distinction matters when deciding whether to ship a release that requires hashability.

The dashboard and billing cases are fictional calibrations. No billing preference was recorded. The review supports deferring, declining the options or saving a decision and downloading a separate replayed test. Nothing is applied.

Next, use a pending change with a real maintainer. Record their decision before showing the example. Track whether they change the decision or adopt the test and whether accessing existing Deltas saves enough work to justify integration.

[Original pilot](PILOT.md) · [Architecture](README.md)
