# One guaranteed change and one missing response

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Keep the fixed-list depth-three model and Round 2 Target.observe of static but exclude zero. Identify which one of the m private states is active. Guaranteed.optimum gives the exact price under at most one visible whole-response loss. For m≤1 the empty list works. Otherwise the cost is ceiling(2m/3). The arbitrary separated graph requests and the two-bit questions have the same budget by the adapters. Guaranteed.distance requires two differences per distinct pair.

If a label is untouched, every other label needs two hits. Include the separate two-label bound from distance. Otherwise each label is touched and at most one label touched only once can appear in each question. Two sharing that question could lose their only difference. Guaranteed.meeting accounts for overlap. With q questions and t such labels, t≤q and 2m−t≤2q. Guaranteed.suiteLaw constructs tests (x,y) and (x,z) on each triple plus one singleton request per leftover label. Different triples have disjoint support. With three labels this takes two responses. With zero also possible, three would be necessary. Simply doubling a default plan on six labels takes six instead of four.

Compare [Hamming](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf) and the [bounded separating system discussion, §3.10](https://arxiv.org/pdf/1309.6731#page=10). The two positions in a question give separate bits, while the entire question is erased together. The exact result concerns this restricted alphabet and the graph realization. A Sol challenger found the same charging argument and the repeated-plan loss. A separate Sol checked the two-label and transfer cases. Costs unknown.

guaranteed_control.py ruled out 893 shorter multisets through m=5 and checked 35 construction cases through m=8. The disposable parent graph is a correspondence check for ranks and absence only. Neither the guarantee nor the failure process is inferred from Vepo.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3328 from 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27 to fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974. Sync and all 638 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 534 modules, 2,627 theorems. Dependencies overlap, propext 2,486, Classical.choice 2,271, Quot.sound 2,364, 139 axiom-free. Retry, static and guaranteed share one guarded revision and clean replay. Controls used shared fresh temporary Lean objects with guaranteed_control.run first followed by loss_control.run and retry_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-guaranteed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/guaranteed_control.py
    CHECK_CHANGED_FILES="$(vepo ls fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974 research/lean)" vepo check

Next allow output collisions.
