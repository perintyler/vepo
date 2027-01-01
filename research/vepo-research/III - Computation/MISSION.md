# Shared Computation

Your dedicated Delta is `vfr-1219-computation`. Read the common CHARTER.md and BASELINE.md. Your first investigation below is a starting proposal. Pursue a better one if you explain the advantage before looking at results.

Discover how close a system can come to paying only for distinct computation across related revisions. Seek a lower bound, an algorithm approaching it and evidence that the algorithm preserves independent verification.

Start with one deterministic observer. Compare independent execution, the existing within-input optimization and a proposed cross-revision method. Define precisely what can be shared and which inputs still require independent authentication. Try an incremental, variational or entirely different representation. Test each result against exact independent replay including order, errors, diagnostics and unavailable inputs.

Include low overlap, true dependency changes, missing objects, tool or recipe changes, target moves and repairs. Count physical operations actually performed and work required to establish reuse. Keep requests, parser calls, bytes and full checks separate. The historical 184 to 84 reduction counted acquisitions within independently bound inputs. Another projection reduced 704 requested occurrences to 22 with 20 parser calls in either arm.

Evidence in vepo-study/ includes REPORT.md, production.patch and map/REPORT.md. Compare [variational execution](https://www.cs.cmu.edu/~chupanw/papers/oopsla18.pdf) and [Riker](https://www.usenix.org/conference/atc22/presentation/curtsinger).

## Persistent mandate

Discover the limits of shared computation across evolving software. Derive bounds and build a Vepo implementation that eliminates genuinely repeated work while preserving independent verdicts, diagnostics, failures and provenance. Challenge it with exact replay. Own this line across successive experiments. Set your next question from the evidence and advance without waiting for assignments. Follow CHARTER.md for independent review, exchange and resource requests. Your first result begins the next investigation.
