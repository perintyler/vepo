# Three bytes of stale advice on a native Vepo stream

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. One isolated fixture with 48 full pins and distinct loose commit gates over the same tree, two private file classes per pair. Registered incidence as in large177. Changing availability is hidden and fixed during a snapshot. Current evidence must be obtained every time. This is a test of acquisition traffic at fixed verified registration, with no general filesystem trust claim.

## Static cover and scheduling

For a pair take label 0 for both live, 1 or 2 for just that row live and a wildcard for neither. Action 0 packs the first row. Action 1 or 2 asks for left.go on that row first. These are the advice186 actions. To avoid loss at all three pairs choose one of 000,011,101,110,222 avoiding all labels at corresponding positions. Exhaustion checked all wildcard extensions. Sol gives an equivalent construction and the lower bound. Each possible first label needs at least three eligible suffix centers for nine suffixes. Each center is eligible twice, so at least five centers are needed. This is the binary subcube cover of [Kuang and Wang](https://arxiv.org/pdf/2608.13252), whose general constant-factor construction also gives a static alternative to the adaptive zero-rate-endpoint algorithm of advice186. Our contribution here is the native acquisition and stale steering test.

Take the first eligible index per triple on the previous observed mask (initially all dead), pack eight digits base five in 19 bits, send three bytes. Up to 40 center tests and eight radix steps per mask in each direction. Codebook discovery used 9584 subsets after normalizing the first center, unnecessary in deployment. Decode before gathering. Pack the action-0 first rows together, ask for left on their surviving partners' opposite rows and all singleton starts together, then right on the other rows for surviving singleton starts. Pack remaining partners of failed starts. Finally group any missing required classes by path on live representatives. Gate errors precede payload losses, which certify only the named failed digest. Each evidence choice remains valid with a false hint.

## All duplex bytes including advice

| block | coded | previous 48 bits | pack first | weighted mixture expected | packed rectangle | two singleton vectors |
|---|---:|---:|---:|---:|---:|---:|
| 27 jumps |593235|592844|581744|589107|619246|939845|
| 27 stable |553878|553959|581742|589105|619245|939843|
| 14 single gate flips |288991|289472|301284|306306|318710|487396|
| 8 targeted |191610|172470|170820|169801|186880|278372|
| 6 payload disruptions |114868|112720|120398|114150|124352|203952|
| 3 restorations |54750|54759|58183|56833|62685|104607|

For the 48-bit prior pack unless previously both live, then start singleton on row one. Its particular policy can itself use just 24 retained bits. Weighted mixture uses one shared independent draw of constant action 0,1,2 with probabilities (17,13,13)/43. Linear combination of measured arms rounded once per block. This equalizes intact row loss at 2431/43 per nonwildcard against fixed inputs. Sol's suggested uniform mixture does not equalize unequal losses. A triple can lose up to 561 (222), not always 517. No minimax claim including headers.

Each jump traverses independently shuffled ternary triples per block (seed 187). Stable repetitions reproduce row optimum 541512, plus 12285 framing and 81 hint bytes. Perfect current coding there costs 998298 if one first buys the entire left vector to learn gates and discards it, so this is a specific redundant acquisition counterexample. The cost drops to 553878 with external current knowledge. The full fixed diversified arm costs 593172. Stable coded requests 1872 positions on 1296 targets in 108 calls vs pack first 2160 on 1296 in 81 calls. For targeted changes each new label matches the stale action. Every pair pays a penalty totaling 32208 across these snapshots. All nine arms gave all 16320 exact ordered destination verdicts each, including unavailable inputs, and all on-tape rows matched native controls. Rotating fresh reports matched with 2833 parses. Each warm arm performed 48 parses. Thus no warm parse reduction here. Registration used 385 setup launches. Total 576 Vepo launches, 2950 stream calls, 89346 requested positions and 602 withdrawals with checked restoration. No laptop timing.

Replay Python 3.13.12 in an adjacent private copy with large177 dependencies. Run codebook.py all then python3.13 -B run.py "$OUT/new1" "$(which vepo)" "$L" "$OUT/payload1.json.gz" saving output to test1.txt, with checked bind61 library L and new private root. Put evidence beside audit.py and run audit.py 1. Rows list paid total, wire, body, modeled diagonal penalty when tested, calls, positions, targets, parses and recoveries. The matching bound in run.py is a position floor, distinct from the intact byte optimum. Next seek savings below warm parser miss counts on genuinely distinct inputs.
Evidence manifest SHA-256 30cef0b1191c53ebb8972e7422f94e91b4ff8bcdca5f3eb9de7c479c0d9280a4.
