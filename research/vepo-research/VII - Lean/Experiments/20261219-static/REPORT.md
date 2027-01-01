# Exact price of a list fixed before any response

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

FixedLoss.Seen keeps positions in the ordered transcript and marks at most e entire replies as lost. The outer Option is distinct from a returned absence. FixedLoss.distance proves decoder existence exactly when every two states with different desired answers have response Hamming distance at least f=e+1. Otherwise erase all differences. Conversely every possible state compatible with a received list gives the same answer. This existence proof uses classical choice. The result specializes [Hamming's distance method](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf) to function recovery with constrained requests.

Include all states 0 through m. Target.observe is the Round 2 ordered maximal word plus full and maximal lexical winners on separated append requests in the depth-three family. FixedLoss.same transports feasibility in both directions via the paired equality simulator. A private label i with F(i) different from F(0) must occur on f different requests, comparing i to zero. Repetition within one request contributes once. This coverage suffices because the two bits are separately recoverable. Let r count those labels. FixedLoss.optimum gives zero if r=0, otherwise max(f, ceiling(rf/2)). Each response touches at most two distinct labels. FixedLoss.batchLaw attains the lower bound by repeated pairs and, for an odd tail of three, triangles covering two layers each and a final partial layer if needed. A lone label needs f requests.

For identification with m=2(e+1), FixedLoss.separation gives (e+1)² fixed versus 2e+1 adaptive, a difference of e². At r=3 and e=1, repeating the noiseless plan would take four requests while three suffice. These counts require stable answers, visible erasure locations and the full observation. Pooling the two bits or losing the baseline changes the problem.

The shared Sol challenge stressed distinct bits. The independent type review confirmed both strategies and the separation. See retry for assignment records. loss_control.py checked 360 ternary tasks, 620 multisets and 876 erasure masks. An initial Lean evaluation needed an explicit pair type. The disposable native chain checks ordered parent data and returned absence. Erasures are injected in the model only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3328 from 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27 to fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974. Sync and all 638 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 534 modules, 2,627 theorems. Dependencies overlap, propext 2,486, Classical.choice 2,271, Quot.sound 2,364, 139 axiom-free. Retry, static and guaranteed share one guarded revision and clean replay. Controls used shared fresh temporary Lean objects with guaranteed_control.run first followed by loss_control.run and retry_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-static/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/loss_control.py
    CHECK_CHANGED_FILES="$(vepo ls fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974 research/lean)" vepo check

Next exclude baseline for one erasure.
