# Exact information planning for a finite Vepo hypothesis table

Private research/foundations/information.py takes positive integer hypothesis masses and deterministic job outcomes. It chooses batches to maximize information about a target label under worst-path job and wave caps. Default distinct labels maximize transcript entropy as in F81–86. Jobs may have more than two outcomes here. Ties minimize expected jobs. A returned plan includes the supported branches and surviving hypothesis indices. Following an absent reply fails explicitly. A compatible reply from outside the supplied model can still mislead the user.

## Algorithm

At a leaf of mass w with target class masses c_i, store the exact rational

    w^w / ∏_(c_i>0) c_i^c_i.

The binary logarithm of the product across leaves divided by total mass is conditional target entropy. Minimize the product by enumerating a first batch, partitioning the active states by its joint reply and multiplying the independently optimal continuation scores. Secondary cost is the sum of child weighted job counts plus the batch length times current mass. Include immediate stopping. This works by induction since every branch has the same remaining worst-path cap, and all conditional weights come from restricting the same prior. Memoize by active hypotheses, remaining budget and waves. Jobs constant on the surviving states are unnecessary. This includes all previously used jobs, so there is no need to store their identities in the state.

Sol information_audit verified the recurrence and proposed a selector regression. Three independent bits S,M,T with target T. Read 2S+M and the two versions of T xor M gated by S. Each job provides zero marginal target information. Two fixed jobs give at most half a bit. Selecting the matching follow-up after the selector gives one bit. Discarding all zero-information jobs can destroy the optimum. Compare [BatchBALD](https://arxiv.org/pdf/1906.08158) on joint information and [Yang, Dang and Fischer](https://eecs.wsu.edu/~zdang/papers/entropygain.pdf) on testing trees. This is a small exact reference implementation. The displayed bits are floating point, while decisions use exact products. It limits job count to 24, total mass to 4096, and candidate batches to 100000.

## Controlled offline data

Verified F10-native evidence and its validator before reading final.log, SHA-256 2894ee27ac3e95dd335f5fde0292b80a7e06577b00fecf7e19a4d95139aa8643. Only complete columns from the six-proposal fixed and named arms on the clean and six single-fault worlds were admitted. These are masks 3,5,7,24,40,56 and their recorded per-file issue masks. Use a uniform analysis prior. For the binary comparison project each reply to whether any issue is present. Thus both channels operate on the same finite menu and all outcomes are grounded in recorded observations. No new native test was run.

| Channel | Budget | Waves | Bits | Expected jobs |
|---|---:|---:|---:|---:|
| Named | 2 | 1 | 2.807355 | 2 |
| Named | 2 | 2 | 2.807355 | 11/7 |
| Binary | 2 | 1 | 1.664498 | 2 |
| Binary | 2 | 2 | 1.950212 | 2 |
| Binary | 3 | 1 | 2.235926 | 3 |
| Binary | 3 | 2 | 2.807355 | 3 |
| Binary | 3 | 3 | 2.807355 | 20/7 |
| Binary | 4 | 1 | 2.807355 | 4 |

The named two-wave optimum can stop on the first positive group. This is valid only with the one-fault restriction. F10's negative control with two issues is intentionally outside this table. These are counts of targets, excluding read, composition and validation overhead. No runtime or deployment extrapolation.

## Verification

Python 3.13.12, seed 87, python3.13 -B corrected.py with the frozen sibling F10-native log. Checked every modeled response path in twelve panel settings and compared with independent enumeration of binary two-job policies on 80 generated weighted tables at one and two waves. The independent comparison uses information rounded to ten decimals and exact expected job cost.

The original experimental counter omitted its increment and reported zero. Preserved first.txt and verify.py. A pre-retry audit bounded that run below 50000 despite the ineffective global counter. The corrected run counted 21260 units with matching outcomes under a 60000 guard. The planner's own limit was separate and unchanged. Charge 50000 conservatively plus 21260 and 45 repeated unit and example checks. Manifest 9bde05fc0dd60c6b0ac63391d6eebcda57242c9db4c8d7482e17cd53f8b88210. No timing or inference estimate. Guarded three files on 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a. Explicit sync and saved bytes and modes verified. Scoped configured check ran formatting only. Saved syntax, all 98 direct Python tests and the documentation example passed. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved edfb7221018d737745f1cac1199df645856f157526145e27503819c57d888435, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next ask when high expected information hides a large risk of an incorrect release decision outside the assumed fault support.
