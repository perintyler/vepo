# When indirect evidence buys an unbounded saving

Use the delayed approval model of DELAYED, including arbitrary stale subideals, exact decisions on fresh labels, add-only jobs, directed updates and unbounded payload. Fix the workload order before optimizing. Height counts vertices on a longest prerequisite chain. The workload order is not added to the prerequisite graph.

## Sharp height threshold

At height at most two all strict prerequisites are covers. A sender can report when all its prerequisites for each target are present. The last such prerequisite forces a change by CHANNELS and this monotone rule suffices even with delay.

At height three the decision version of minimizing changes is NP-complete. The closure constraints in DELAYED are polynomial to generate, and a set of changes is a polynomial certificate. Reduce from [set covering](https://doi.org/10.1007/978-1-4684-2001-2_9) on n elements with nonempty sets of full union, I total incidences and minimum cover size τ.

* Give owner A_i jobs p_i, u_i and r_i for element i. Each set s has a separate owner of one job c_s.
* Impose p_i below c_s below u_i for every incidence. Add q above all r_i on its own team. Create m targets, each on its own team and each above q and all p_i.
* Use the trace in layers p, c, u, r, q, targets. All unspecified prerequisites come only from transitivity.

The exact unrestricted cost is

    2I + n + m(1+τ).

Both directions on every incidence force one change for c_s and u_i. Each r_i forces one toward q. For one target, q forces a change from its owner. To prove p_i, closure starts with all p and r and q. Filling A_i adds u_i and forces all incident c_s. No other element owner's job is a descendant of p_i. The options for that requirement are therefore an A_i change or any of those incident set jobs. One set job can discharge every element it contains. Each singleton option can be replaced by a containing set without increasing cost, proving the formula. Already m=1 gives hardness for the total and for a single chosen target receiver.

Under label monotonicity across **all** local ideals the cost is 2I + n + m(1+n). The per-channel interval bound in DELAYED forces one direct message from each A_i to each target. This restriction is stronger than increasing counters just on the chosen trace. For one universal set and m=n, unrestricted cost is 5n and monotone cost is n²+4n.

## Smaller evidence messages

The general DELAYED construction sends full off-trace information. Relays instead compiles one short proof program per cover p into receiver R.

Start with the strict predecessors of the target j. Maintain the implication that if j is legal and nobody has yet proved p, this whole set X must be complete. If R already sees a descendant of p, its own state proves p. Otherwise consider each affected sender and its required local subset N in X.

* If there is a chosen transmission t between that sender's first p-descendant and the end of the required prefix, certify p when a descendant is present and either t is present or N is complete. Finish this proof.
* If no sender has such a transmission, each prefix fill that adds jobs gets an exception test. Certify p when N is complete but the filled prefix is incomplete. Continue with the enlarged, downward-closed X.

Each assertion of p is true even if delivered late. At a fresh legal insertion the absence of exception reports justifies all prefix extensions by induction. The final certificate or the receiver's own evidence must fire. On the training trace exceptions never fire and final certificates turn on at their chosen points. This reaches the DELAYED optimum. On any topological insertion trace each final test changes at most once and each exception at most twice, bounding changes by the number of final tests plus twice the number of exceptions.

## Evidence

Run python3.13 -B -m unittest test_relays. Tested 230 cover constructions on all coverable systems of distinct nonempty subsets of one to three elements, with one and three targets. Both exact formulas held. Verified 21,243 independently stale receiver cases in 1,005 small orders and assignments.

On d6036f206787580a4b0f6d8548b43e1579589ecf repeat the eight DELAYED designs. The general minima are unchanged. All were reachable without exceptions. In the alternate RESIDUALS order the 16-band general protocol fell from 2,082 updates to 50. The specialized monotone design still uses only 46. On the four random assignments the smaller general protocol uses 115,202,243,266 changes respectively versus the earlier 221,617,958,1,372. No assumption of universal superiority is warranted. A different objective is to choose one protocol good across multiple measured traces.

Sun Dec 20 00:02:49 UTC 2026 parent 7ba1b181e3b208c61f8c443aa91e591b7e1046ce97bc536aedbd01751ae19cff new 24bbd2fdc112d94f42db7fd21bb8e5282282dbf462efae461602ee4629c688db op 3466. Clean CLI MCP 2bb27f6. Verified 553 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 571 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol relays_review verified cover count and distinction between trace and order monotonicity. Next optimize a shared protocol across multiple traces.

Evidence manifest SHA-256 dafe5799045247691fe0042156cd5015f79b3b484d917cd3855ba4d7b407bf83.
