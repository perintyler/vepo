# Optimal two-order synthesis is complete for the second existential level

Given a finite add-only job poset, ownership, two legal orders and budget B, ask whether some causal protocol costs at most B directed label changes summed over the orders. CAUSAL requires correctness across every legal history, fresh exactness and safety under independently stale labels. Each sender sees only its local ordered completions. Label alphabets are unrestricted.

**Theorem.** This decision problem is Σ₂ᴾ-complete, even with height four. It remains complete counting only messages to a designated receiver. The reduction produces instances with optimum exactly B or B+1.

For membership guess a cut mask of polynomial length, one bit per measured local prefix and recipient. Test its price and universally exclude legal ready prefixes missing a proof. CAUSAL gives completeness of these canonical labels even against arbitrary protocols. CHECKPLAN gives the polynomial witness test. This quantifier alternation matters. Precomputing all rows can take exponential work before solving a hitting problem.

For hardness use the question whether some assignment of k positive-count existential variables leaves a CNF with no satisfying extension. This is the existential-universal form with the final predicate expressed as negated CNF. Equivalently for any polynomial test of two bit strings encode its rejecting circuit computation by clauses enforcing every gate and rejection. A satisfying extension assigns the second string and the gate values. This gives hardness directly from the definition of the second level. Compare [Stockmeyer on the polynomial-time hierarchy](https://research.ibm.com/publications/the-polynomial-time-hierarchy).

## Construction

Normalize each clause to distinct variables, removing tautologies. For each existential variable introduce a companion and enforce opposite values with the two clauses (a OR b) and (¬a OR ¬b). Use CHECKPLAN rings for all clauses including these, padding each with u and ¬v. All occurrences require p. The two measured orders use uniform bits zero and one respectively. The main target in R requires p and w, where an independent y on p's team precedes w on its own team. The measured p team runs p, main anchor, y. The main anchor requires every variable-team job. Every variable team appends an independent marker last in its measured word.

Add the following local prefixes before all occurrence pairs.

* Each dummy has t requiring p and an independent r. Use t,r for u=1 or v=0 on the respective team, and r,t otherwise. Add a separate R job with sole prerequisite r on each.
* Each complementary pair i gets a new sender with measured order q_i, auxiliary anchor, independent y_i. A separate one-job team supplies w_i requiring y_i. Add an R job requiring q_i and w_i.
* On each member team of pair i put h requiring q_i, independent r with its own sole-dependent R target, and t requiring p and q_i. The auxiliary anchor requires both members' t jobs. Use local order h,r,t at bit zero and r,h,t at bit one.

All anchors, y jobs and r jobs are distinct. Measured words add constraints only to their chosen schedules. The fixed poset has height four via p, exit, next entry, main anchor. The ring argument supplies both schedules. One can do p and all q first, variable prefixes, clause blocks, markers, anchors, remaining sender jobs, w jobs and R jobs.

## Exact incoming price

All 2k+2 r events and k+1 w events (including main w) are forced to R on both orders by their immediate targets. They cost 2(3k+3). Budget one further unit per pair.

For pair i expose the legal prefix with p and q_i, the two branch-one prefixes r,h,t, the auxiliary anchor, y_i and w_i. Its auxiliary target is ready. The r cuts disclose no q_i on this branch. The w_i cut also misses q_i. A CAUSAL proof requires an extra cut either on the shared q_i sender path costing two, or at h or t on one member's branch one costing one. These sets of events are disjoint over pairs. Hence a tight solution must spend exactly one unit on each pair, choosing one member and an h or t cut there.

Assign the chosen member bit zero, the other one. Suppose a satisfying extension exists. Set u=0,v=1. Run p, all q, the indicated variable words, the main anchor, y,w and stop. The rings admit this execution. Neither pinned dummy r cut proves p. Neither do the member r cuts. All chosen extras lie on absent branches. The main target is ready without proof, contradicting the plan. This argument also excludes arbitrary label decoders by CAUSAL. Inferring completion merely from the absence of a new label would be unsafe under delay.

Conversely take an existential assignment killing all extensions. Select the branch-one t cut on the zero member of each pair. For each ready auxiliary target, the sender either went off trie and reports q_i or completed its anchor before y_i. In the latter case both t jobs are present. An off-trie member proves q_i, a zero word reports it through r, and with two one words the selected t proves it. The r and w obligations are already met.

For any ready main target lacking proof of p, its sender must have completed the anchor on trie. Every variable team must be on a full measured word, since its occurrences imply p. The dummy cuts force u=0 and v=1. Each selected t forbids the corresponding bit one. The rings force opposite values in each pair and a satisfying extension, impossible. Thus the tight plan works. Even in a no instance a single extra unit suffices by cutting both members' branch-one t in one pair, contradicting complementarity in any missed proof.

## Paying every channel

For other recipients the deadline rule of FANOUT hits the mandatory directed lower bound on both orders. At the main anchor the final job per variable team is its direct marker. For an auxiliary anchor the final relevant job on each member team is its direct t. Each entry needs a single exit, each exit needs p, and h, t and the w jobs take their prerequisites directly from distinct senders. Other jobs outside R have no further obligations. Consequently the sum of marked directed events outside R is a polynomially computable additive overhead. Add it to the incoming budget. This proves the same one-unit split for unrestricted total synthesis.

## Evidence

Run python3.13 -B -m unittest test_quantified. Evaluated all 256 clause subsets over two available bits with one existential, then 40 seeded instances over four bits with two existential. A truth table checked which existential assignments admit extensions. The exact CAUSAL optimizer matched the predicted total in all 296 cases, 272 at budget and 24 one above. Checked fixed height, forced outside cost, actual replay price and readiness before every scheduled step. The runs used 125,867 closure plus covering calls and 46,118 job steps.

On d6036f206787580a4b0f6d8548b43e1579589ecf, CHANNELS assignments and chronological plus RESIDUALS orders, the compulsory directed prefix events all occurred in the exact joint optimum. The table counts occurrences on both orders. Extras measure the price above this lower bound. They need not all admit substitutes.

| teams | assignment | forced | optimum | extra | receivers with extras |
| ---: | --- | ---: | ---: | ---: | ---: |
| 2 | bands | 6 | 6 | 0 | 0 |
| 2 | random | 219 | 219 | 0 | 0 |
| 4 | bands | 23 | 24 | 1 | 1 |
| 4 | random | 374 | 388 | 14 | 4 |
| 8 | bands | 41 | 44 | 3 | 1 |
| 8 | random | 454 | 479 | 25 | 7 |
| 16 | bands | 76 | 89 | 13 | 6 |
| 16 | random | 515 | 528 | 13 | 7 |

This workload has many individually forced changes. The worst-case classification alone is a poor predictor of the search required here.

Sun Dec 20 00:34:31 UTC 2026 parent 24bd59a2e486273b586e53b8856f7a4f0e53e95bc3bf3ffcb48a62264b1bb071 new 5798169393707db21656f7f813e370c7070e24f31b6bd1278e49d07932b297a8 op 3478. Clean CLI MCP 2bb27f6. Verified 577 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 595 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol quantified_review identified a fresh-only limitation and supported the independently stale model. Next remove quantified search with a checkable lower and upper certificate when possible.

Evidence manifest SHA-256 e496281b9d630e9710a9ba616fab11af29515e6521fe70f9e4141fd762eff261.
