# Closing the one-call gap on finite crossing instances

Round 9 Foundations SHA-256 a4c2f422442e02f32552452b67881b085dc5a69593149effdb6104d17983f312. Manifest fff367a3f1dd0166e0c8ef9fd8c9d640107aca7a0b3add5b91035514e526a595.

**The released d=128 example has optimum 165 adaptive calls.** Identification of the damaged worlds takes 164. The last call covers the no-loss possibility and remaining label obligations. The general analytical reduction and the capacity upper bound are checked in Lean. The numerical inequalities and the compact existence certificate at this scale are independently checked by Python. This is a finite result in the released abstract model. Whether U is always attained remains open here.

## What Lean checks

Groups.Plan is an identification tree on a list of remaining group sizes. Cut allows an intact group on either side or a single state on success and all others on erasure. The leaf capacity is one total state. In Footprints the failure lossAt g x removes every path at g except x. Shape describes a disjoint sequence of such groups with distinct remaining possibilities within each. The local alphabet has at least two members. A request can hit the entire group, skip it, or except one possibility from erasure by querying its surviving path. A request including any other local path also erases in that possibility.

RequestCut.fromTest extracts the abstract split from an arbitrary request. Realize.toTest constructs requests for a split by patching one group's row at a time. Fresh guarantees other answers are unchanged. realize proves both directions at every depth. acquire uses the antichain shift and the prior receipt model with independent labels. Uniform.matrix constructs the group premise for a list of distinct group names and distinct items. exactCost gives the end-to-end correspondence at uniform size. Instantiate group and item types with exactly the desired populations. Additional healthy paths outside those lists would also need labels.

Groups.volume bounds total states by the leaves. Crossing.bound bounds the number of sizes at least k+1 by u t k, the release's U(t,k+1). Untouched groups occupy the success subtree, while every touched group keeps at least k on erasure. The counting and volume arguments are combined by taking the minimum. This is a necessary condition even in mixed states. Obstruction.mixed refutes its sufficiency. At depth four (3,4,4,5) passes all these bounds yet has no possible root. The size-five group must peel. The success subtree needs seven more states. One intact size-four and one size-three group fill it, leaving two size-four groups on erasure where only one fits.

Crossing.five and Uniform.fourEight settle the specific five-level obstacle in the release entirely in Lean. Of eight groups of four, keep three whole on success, put one whole on erasure and split four. The erasure side now has (4,3,3,3,3). Send the four intact to success and peel all four threes. The resulting four pairs fit on erasure. Exact full acquisition needs six calls.

## Compact construction

Pack t k g h denotes h groups of k+1 followed by g−h groups of k. A plan for a larger homogeneous list allows dropping groups and shrinking any group, proved by restrict, shrink and pad. A plan can absorb as many singleton states as it has spare leaves by fill. Pack.step is the composition rule. Choose y whole groups for success including all h larger groups. Of the remaining x=g−y, keep e intact on erasure and split x−e. This needs a success plan at (t−1,k,y,h) with k·y+h+x−e at most 2^(t−1), and an erasure plan at (t−1,k−1,x,e). Its special feature is that only two consecutive sizes are needed at a time.

certificate.py first tries padding to a homogeneous maximum. Otherwise choose y=max(h,g−U(t−1,k−1)) and peel as many remaining groups as fit. Each node stores its four parameters followed by zero, one or two references to earlier nodes. check_pack.py independently validates the base, padding or split arithmetic in order and computes U bottom-up. The split choices can be discarded and the references alone checked. The emitted JSON is reproducible, SHA-256 d6edf1a24131c52ac7f84e6346b25e82cd7a62b20a3835026b56fe2a3999edcf including newline. No exponential tree was generated for large cases.

The 28,198 nodes include all 8,256 nontrivial uniform maxima for t=1 through 128 and sizes 2 through t+1. The d=128 example has

    U(163,128) = 1467520900540399816155887580882750519
    g          = 2658455991569831745807614120560689152
    U(164,128) = 6469895897157605081078992289775318073

The certificate includes both the last maximum and g itself. Padding permits comparison against all smaller depths. A deliberately incorrect reference to five unpromoted threes at the 5,4 root overfills success and is rejected on that very check. requests.py expanded 45 small schedules with at most six items per group and through depth eight. All 3,707 individual loss and no-loss cases were identified with the full readable set covered. No native provider with these synthetic footprints is assumed.

## Controls and independence

A fresh Sol critic independently supplied the five-level mixed split and the almost-full obstruction to always peeling. A second Sol checked the split correspondence, shift, indexing, and large-case inference. Its critique prompted replacing an ambiguous corrupted-node test by a direct parent overflow test. Unknown inference costs. The final uniform list specialization follows by induction from the reviewed Shape statements and was replayed separately. [Nikpey, Sarkar and Bidokhti](https://arxiv.org/abs/2412.17751) study group testing with prior correlations. Here the schedule minimizes worst-case calls with a fixed finite family of possible masks and must obtain arbitrary readable labels as well as diagnose. No priority claim.

Exploration is preserved for audit only. search.py reached all tested maxima through depth nine. mixed.py hit its explicit operation limit at six. greedy.py, smallleft.py and its first variants are discarded attempts. In particular smallleft.py could peel one group twice. Its apparent success is invalid. singlepeel.py repairs that error but fails at 5,4. promote.py and pad.py fail at 12,8. allleft.py and nopad.py are exploratory. Only certificate.py with its independent checker and the listed Lean modules support the claims. Proof drafts needed explicit list sum and concatenation lemmas and a corrected induction binder. The abstract bound alone is no construction.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3121 from ad744f20343c395d7273e9a6adecd59abeb386422ed2698870924f652b89909e to 0a236da5b60a8e998c30180514893f64b3969503bb818701f78156dc4ebdbdae. Verified all 84 paths at full mode and byte equality. Clean CLI/MCP 2bb27f6. Python 3.13. Scoped check selects cargo fmt only, inherited host lock advisory and no Rust tests.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 9
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cross/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/certificate.py | python3.13 -B research/lean/check_pack.py
    python3.13 -B research/lean/certificate.py | python3.13 -B research/lean/requests.py
    CHECK_CHANGED_FILES="$(vepo ls 0a236da5b60a8e998c30180514893f64b3969503bb818701f78156dc4ebdbdae research/lean)" vepo check

Pinned Lean 4.37.1 clean audit of 57 modules and 369 named theorems, 44 axiom-free. Overlapping counts of propext 325, Classical.choice 281 and Quot.sound 301. Next investigate a universal arithmetic invariant or a narrower constructive theorem. Round 10 verified.
