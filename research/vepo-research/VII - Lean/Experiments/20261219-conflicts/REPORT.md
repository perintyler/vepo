# One list for targets with different domains

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

In the depth-three family exactly one private label is active. Target a is required on labels satisfying P a and returns F a there. One fixed list must serve every target through its own decoder, with up to one visible whole reply loss. Conflicts.edge joins labels requiring distinct outputs on a common domain. Conflicts.distance requires two differing coordinates on every edge. Conflicts.transfer moves this condition between legal Round 2 Target.observe requests and paired equality bits. Conflicts.arbitrary realizes any symmetric irreflexive relation by Boolean targets on two-point domains. There is no transitivity restriction.

Conflicts.optimum gives a certificate iff the budget suffices. Choose a set meeting each conflict edge. Its complement can remain untested. Force two hits on every chosen label adjacent to an omitted one. Repeatedly pair two unforced, nonconflicting labels for a single request each and remove them. At any point one may stop and split the remainder into l light and h heavy labels, putting all remaining forced labels in the heavy group. Charge max(l,h+ceiling(l/2),2 if h>0 else 0). The total includes the paired requests.

The lower argument uses the actual hit set, peels singly covered pairs sharing one request and charges the residual hits and singly covered labels separately. The construction uses triples and heavy-only coverage. When two lights and two heavy labels remain, the path light-heavy-heavy-light suffices. This avoids stranding the final heavy on a single request. The certificate is existential. A terminal schedule can increase coverage and still meet the budget.

Compare [On zero-error source coding with decoder side information](https://scl.ece.ucsb.edu/sites/default/files/publications/d03_3_0.pdf#page=2) on confusability graphs and [function-correcting codes](https://arxiv.org/pdf/2102.03094) on output-sensitive distance. Here a symbol is constrained to arise from an actual query on a particular depth-three graph family, and the cost counts query attempts. No complexity or novelty claim.

A fresh Sol proposed a matching reduction and the final-heavy caveat. The independent type review verified the fixed forced set and the certificate quantifiers. Costs unknown. conflicts_control.py tested all 1,100 simple labeled graphs through five vertices against 4,202 multisets of canonical graph requests. It computed the response distances using a separate graph evaluator and compared the optimum to both the recursive price and the matching formula for each graph. The native disposable graph checks parent relations, lexical order and returned absence. Target promises, synthetic graph variations and erasures are model assumptions.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3343 from 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c to e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a. Sync and all 690 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 579 modules and 2,768 theorems. Overlapping dependencies propext 2,623, Classical.choice 2,405 and Quot.sound 2,497, with 143 axiom-free. Conflicts, matching and adaptivecover share a guarded revision and clean replay. Controls used shared fresh objects with adaptivecover_control.run first then conflicts_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-conflicts/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/conflicts_control.py
    CHECK_CHANGED_FILES="$(vepo ls e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a research/lean)" vepo check

Next reduce to a matching formula.
