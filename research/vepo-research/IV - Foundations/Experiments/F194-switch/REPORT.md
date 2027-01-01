# A paired verifier can halve traffic yet increase file reads

The Vepo implementation in research/foundations/switch.py takes a caller-fixed alternatives panel with 1 to 4096 rows of four saved syntax expectations. Use two private worker waves with one position per row and three independent verifier waves with at most 3t logical positions. Each adjacent pair shares one message bit. A final odd row takes a separate bit. Only send the bits. Bind the panel externally. A fabricated schedule cannot certify an output without either two observed passing positions in one pair or an observed failure in each. Reject otherwise. Each side caches raw flags by full saved ID and path.

For two rows ab OR cd and ef OR gh the worker reads a, then sends e if a=0 or the complement of g if a=1. The second address therefore depends on observation. [Action-dependent side information](https://arxiv.org/abs/0904.2311) motivates distinguishing acquisition from message size. The local procedure is given in SWITCH.md and verified exhaustively. For arbitrary independent bits the fixed-placement worker optimum at t probes is t bits by F187. This implementation needs ceil(t/2). It reaches the minimum possible worker reads because composition with the verifier gives a deterministic full evaluation, which can require 4t. It does not improve that combined worst case.

## Error caught and corrected

Sol switch_guard found that the F193 report had mistranscribed the action when m=1, the first verifier answer f is zero and a is zero. The corrected final batch reads c,d,g,h. Probe h was omitted in favor of e in that report, which fails on a=b=c=d=f=0 and e=g=1. The frozen opposite.txt has the correct schedule. A separate dated F193 erratum and both regression inputs are retained. Use the erratum with F193.

The direct suite tested every input and every hint for single rows and pairs. A separate holdout matched all 2944 verifier probe selections in these pair cases against the two frozen schedules, including wrong messages. It also checked 83 seeded panel sizes through 4096 with a shared source and conflicting expectations. All 183 tests passed. The example passed.

## Native comparison

On the exact three synthetic expectation panels and saved revision of F191, in order zero, drop and exception, every returned answer agreed. The following counts exclude transmission of the caller's own query and private worker traces.

| Measure | F191 | Paired |
|---|---|---|
| Message bits on 44 rows | 42 | 22 |
| Worker logical reads | 44,45,44 | 44,44,44 |
| Verifier logical reads | 110,89,110 | 111,111,111 |
| Distinct verifier sources | 82,50,82 | 79,79,79 |

The paired protocol cuts traffic and does worse on the middle panel in both read metrics. On the other two it uses more logical probes but fewer distinct sources. All first a values were zero, so the worker used only its e branch. On the new saved revision a second fixture used all 84 clean research Python sources for 21 rows of mixed synthetic outcomes. The worker used 21 probes and 11 bits, and the verifier used 60 probes. All results agreed with the truth table. Twenty native calls overall. No timing claim.

Replay python3.13 -B -m unittest discover -s research/foundations -v. With PYTHONPATH set to the Slot research/foundations directory execute holdout.py and native.py by path from the Slot, retaining F193 schedules and F191 syntax.json at their relative locations. The configured saved check scoped to three paths ran only cargo fmt and kept the existing Cargo.lock warning. Counts 153784 holdout units plus at most 4808 test and 1500 example and native logical positions. Inference unknown.

Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, parent and F191 target 360638ba90aab7c572d4044741de60c7a18cdbf092f04f69835c5a90d1ba8c81, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded new paths, explicit sync lifted zero. Full ID, contents and modes checked against MCP, CLI, ref log and disk. EVIDENCE.sha256 digest 1dbf393c6c396f1ddb855d16fd4bc2aa858cdc6ad34d0e35f1de69e4f4a8731f.

Next test whether the traffic bound is optimal with two worker batches and whether irregular worker assignments can evade it.
