# Optimal approvals without a schedule forecast

Change the information boundary in JOINTVOTES. A channel can now remember its own past. It sees one sender completion at a time and has no foreknowledge of the order. A deterministic sender may send a replacement mask after each event. Count changed masks, initial state free. Every vote once granted persists, requires C complete and must be granted once D is complete. Stale masks can only delay an approval. The fresh conjunction is exact by the same cover argument as JOINTVOTES.

## Every order at its own optimum

Wait until some still withheld vote hits its deadline. Then grant every eligible vote on that channel, including all those released at the same instant. For each send mark one withheld vote due then. It was released strictly after the preceding send or it would already have been granted. Thus the marked windows are pairwise disjoint, proving a matching lower bound even for a clairvoyant sender. The policy attains the trace optimum on every legal interleaving at once. It makes no claim for protocols that avoid positive per-channel votes.

Batcher consumes local jobs once in legal order. Its label mask records vetoes. Two remaining counts per vote, the ready mask and an index by job avoid rescanning all targets. On an ideal it suffices to count the maximal elements of D, which include C. compile_stream uses only the fixed test definitions and ignores the forecast field last. Each maximal incidence gets one visit for an entire execution. Count mask operations separately from bit costs and preprocessing. The API assumes valid predecessor closures and a legal input stream.

## A tight memory obstruction

Given the completed set, for n flexible votes (strict C inside D) n bits suffice for order-dependent state. All counters and eligibility flags can be recovered from that set. Fixed votes have a forced value. The n previous grant bits determine every subsequent send. The implementation caches these derived facts for speed.

There is a channel needing all n bits, even if only future send times are observed. Use independent sender jobs a,b and x_i,y_i for each i. Two fixed votes require a and b respectively. Vote i has C = {x_i}, D = {x_i,y_i}. These windows are realizable by adding an intermediate job on another team above each y_i and giving the corresponding receiver job that parent and x_i.

Run x_i for a subset S, then a, then the remaining x_i. This reaches the same ideal for every S. Continuing with b and then all y admits two sends and forces their locations at a and b. Hence the only prefix send was at a. No i outside S can already be granted. For each i in S use instead the continuation y_i,b,remaining y. Two sends still suffice but require granting i at a. Causality forces exactly S granted at the shared ideal. Probing with y_i before b now requires a send iff i was outside S. Thus the 2^n states are pairwise distinguishable even without inspecting payloads. This counts all order-dependent information available to the sender, including any accessible cache of previous labels.

## Validation

An independent subset-of-event oracle agreed on 59,531 cases, all orders with all triples of windows through three sender jobs and all pairs on four, repetitions allowed. With n = 10 all 1,024 probe signatures were distinct. Run python3.13 -B -m unittest test_onlinevotes.

On d6036f206787580a4b0f6d8548b43e1579589ecf, CHANNELS assignments and chronological / RESIDUALS traces, all 498,000 fresh pending decisions matched. Each price matched separate DELAYED monotone optimization. Direct grants each C immediately. Divergence counts channel and sender projection pairs seen with different masks. Visits count indexed incidences per trace, compared with retaining every sender prerequisite in each D.

| teams | assignment | sends by order | direct each | divergences | visits | full |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 2 | bands | 3 / 3 | 5 | 0 | 9 | 585 |
| 2 | random | 110 / 109 | 114 | 0 | 157 | 7716 |
| 4 | bands | 12 / 12 | 15 | 0 | 30 | 1010 |
| 4 | random | 195 / 193 | 202 | 0 | 260 | 6496 |
| 8 | bands | 22 / 22 | 30 | 1 | 65 | 923 |
| 8 | random | 241 / 238 | 246 | 5 | 291 | 3994 |
| 16 | bands | 44 / 45 | 55 | 0 | 99 | 704 |
| 16 | random | 264 / 264 | 266 | 0 | 298 | 2270 |

These six divergences of the greedy implementation are avoidable on just the two measured traces by JOINTVOTES. No minimum memory claim follows for this Git workload. The lower bound requires achieving optimal cost on every order of the constructed family.

Sun Dec 20 00:10:47 UTC 2026 parent e924311079b62580812c5c80ee9f595329a3c2fb07e01ad2050ad4414bb271d9 new 3b163e74e099a4ed33f4317a1d6c03d09bb34bc78f119c43bea1a187db54826a op 3469. Clean CLI MCP 2bb27f6. Verified 559 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 577 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol onlinevotes_review independently recovered the distinguishing family. Next quantify static overhead.

Nearest methods. This reuses interval stabbing from DELAYED. Compare the acknowledgment cost plus delay cost in [Online TCP Acknowledgment Under General Delays, equation 1](https://drops.dagstuhl.de/storage/00lipics/lipics-vol392-approx-random2026/html/LIPIcs.APPROX-RANDOM.2026.26/LIPIcs.APPROX-RANDOM.2026.26.html). Here unannounced prerequisite events define hard inclusive deadlines with immediate service allowed. The greedy disjoint-window proof is elementary. The additional claim concerns memory at identical software ideals when every order must achieve its own optimum.

Evidence manifest SHA-256 eb270deaf1d5142a1be556ef19615a9ae4cc0be7dbfddb547332c0ec43e6d76f.
