# The strongest static label abstraction

Fix SYNCLABEL's exact scheduling observer. At each vertex take separate minima of the finish coordinates, one per label, and of running height. A job reads the maximum of its labels (zero if empty), adds its nonnegative duration, writes the result to every label it carries and raises height by max. This is the FLOORS abstraction. Compare computed bounds, rather than exact route behavior, which all valid representations share.

## Ordering representations

If each support of one assignment is contained in some support of another, the second has weakly higher lower bounds on all starts, finishes and heights. Compare each old coordinate with its chosen new one. A job touching the old coordinate also touches its image and has a weakly higher computed start by induction. An update of the image alone cannot decrease its value. Joins take minima over the same incoming edges and preserve all inequalities. This applies also with at-most work budgets using equal shifts.

Thus labeling by **all maximal compatible cliques** of jobs simultaneously gives the greatest lower bounds of this entire family. Compatibility means no common route leaves the two incomparable. Every valid support is a clique and lies inside a maximal one. Every original label extends, so all old covers survive, while every new overlap is safe. A smaller solution can greedily enlarge the existing labels, keeping at most the original number. Use [Bron and Kerbosch's pivoted clique enumeration](https://ics.uci.edu/~johnsong/papers/Bron%20and%20Kerbosch%20-%20Finding%20All%20Cliques%20of%20an%20Undirected%20Graph.pdf) with an explicit cap for the full construction.

## Exponential representation, unbounded loss

Sol cliquefloor_review verified the comparison and supplied the following separation. Between zero-duration synchronizations on both files place n stages. Each can run x alone, y alone, or x then y. Here x and y each take one unit on different singleton files. Use a shared x arc and shared y arc in the stage, with zero-cost empty connectors for the three choices. Thus no label may contain both x and y from one stage, because the third route leaves them incomparable. Jobs from different stages are ordered through the synchronizer. Choosing one unit job per stage therefore gives at least 2^n distinct maximal cliques by extension.

Every concrete route has height n. At each join any given coordinate can avoid being updated by a unit job via the other single-job choice. Empty connectors on that route cannot share a label with its unit job, so at zero starting coordinates the minimum returns to zero even with connectors. The synchronization therefore also finishes at zero. The separate height lower bound is one. This construction concerns general job DAGs. It does not assume nonempty snapshot differences for all edges.

## Evidence

Run python3.13 -B -m unittest test_enrich. Exhaustive subset enumeration agreed with every maximal family on the 4,164 two-file graphs from SYNCLABEL. The dominance inequalities held, and the strongest floors strictly improved over the original somewhere on 128 inputs. The separation through five stages gave 5, 10, 17, 28 and 47 maximal cliques. Literal enumeration reached 243 routes with height five versus bound one.

For d6036f206787580a4b0f6d8548b43e1579589ecf enumeration exceeded 1,000 cliques. Compare the REMAP search with the same two incumbents. Floor counts compare original job starts with the real-file pass, before the terminal sentinel.

| Representation | Labels | Incidences | Higher / lower floors | Search edges | Charged comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Real | 432 | 5129 | 0 / 0 | 2475 | 56162 |
| Synthetic | 19 | 921 | 0 / 341 | 4392 | 166688 |
| Both together | 451 | 6050 | 52 / 0 | 2475 | 56162 |
| Greedy extension of synthetic | 19 | 2329 | 52 / 0 | 2475 | 56162 |
| One label per possible cover | 1158 | 2316 | 0 / 359 | capped | capped |

All completed searches reproduced the eleven weighted optima. Cover-only exceeded the comparison allowance at edge visit 6,686. Greedy extension retains the minimum alphabet and restores the baseline search edge count at a cost of 1,408 additional incidences over synthetic. This experiment changes both timing approximations and profile structure. It cannot isolate their causal contributions. Identical search counts do not imply equal runtime or verification effort.

Next investigate directional timing channels. Multiple independent writers could contribute a maximum without reading it first. This can combine mutually incompatible jobs in a lower bound, escaping the clique obstruction.

Sun Dec 20 02:36:09 UTC 2026 parent dce14676857399da447ce501d0ddf8f92eecf770761dca2fbff01775d0b5baf9 new 454017148d040046b16223844507a5a59b1264efb8d38efba89b6569cc0d5c63 op 3537. Clean CLI MCP 2bb27f6. Verified 685 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 710 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol cliquefloor_review supplied the synchronized gap. panel.py reads expected costs from 248-conditional/panel.txt. Next directed channels.

Evidence manifest SHA-256 a623d207081237d316fe7fcdc0f752054d9302f2569fcf854fbf7f0cbaade5fa.
