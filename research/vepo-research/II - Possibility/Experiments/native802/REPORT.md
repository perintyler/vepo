# Minimum signed cost, multiplicity and a source witness in a factored representation

Private 5123e855cebe7a7e6ef1620980d2f3d2cb416c7768f5a1cc6bb36c396330103d → a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1, vfr-1219-possibility op 3820, five new files under research/possibility. Base d6036f206787580a4b0f6d8548b43e1579589ecf, verified Slot 23. CLI and MCP 2bb27f6 matched upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c before the edit. binomial801 7ba07ef3907085bb0b08760dcb89ddfb11357915fe00436dfdbd87fdfa083aff. For standalone use python3.13 -B research/possibility/source_score.py, for full private replay from the Slot bash "$E/replay.sh". Serial local bounded runs.

The proof in SOURCE_SCORE.md combines [factorization](https://www.cs.ox.ac.uk/dan.olteanu/papers/oz-icdt12.pdf), [reverse derivatives](https://arxiv.org/abs/1301.3847) and [algebraic counting](https://arxiv.org/abs/1211.4475). The specific result integrates the factored labelled spectrum, power blocks and signed price pass with exact multiplicity of distinct edits at their minimum physical distance. A fixed number of upper branches needs only the cheapest differences. Among three equal differences with two required upper branches, a single sorted prefix misses two of three optima. Sol independently derived the cutoff binomial and warned that nonunit branch multiplicity would require coefficient extraction. The implementation groups singleton pairs only. It retains one mask per minimum, accounts for complemented aliases by affine translation and verifies the selected physical witness separately.

402 exhaustive physical grids, stride-three, zero-step and invalid-input tests pass. All 26 histograms and every modal vote match prior controls. Combined arithmetic product and reverse degree slots are 23446661, identical to binomial801. The original comparison had 65132935. Those counts exclude discovering interactions, proof transformations, new price work, large-integer costs and physical verification. For signed price j mod 13 minus 6 on constructed source inputs the results are

|input|mode|minimum|visible ties|extra degree splits|priced states|representative paths and bytes|
|---|---:|---:|---:|---:|---:|---:|
|double|426|−1424|17697865843019474796544|735244|120914|90 and 276169|
|greedy|409|−1387|1551819110732672237568|2566665|361437|91 and 263414|

Both representatives were checked by a separate pinned physical solver. Both scores agree with binomial801. The modal mean disagreement objective priced at 300 millionths per byte matched both rounded785 endpoints, 57712 and 53867 bytes, two ties each after preferring larger bills. The default on double gives mean 435.9448068022904 rounded. The large populations are constructed on real revisions. A representative reparse provides no guarantee of behavior or cost savings in use.

Scoped vepo check selected cargo fmt only with the host Cargo.lock advisory. Separate Python suite 416 passed. Earlier full Rust failures remain outside this scope. 
The saved default output matched the staged copy byte for byte. The signed JSON run recovered 510 selected occurrences on double. Both native commands reconstructed and reparsed one source image. Replay compares the full panel again using saved imports. Next determine which labels are fixed and which are optional among these ties and the exact cost of reversing each.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence ea959c0d1bf480d794a34f7fd1edf9efcb0c88c1b2239ff49b338a0e0c91f5ae.
