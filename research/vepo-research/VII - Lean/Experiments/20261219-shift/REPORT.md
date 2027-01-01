# What the last request has to accomplish

Round 9 Foundations SHA-256 a4c2f422442e02f32552452b67881b085dc5a69593149effdb6104d17983f312, manifest fff367a3f1dd0166e0c8ef9fd8c9d640107aca7a0b3add5b91035514e526a595. Round 5 Possibility b910fe5a3c6848a8f144c10223e9ad0294c7c56332d14c6c5958ef13ca038c0d, manifest 9361ab9b835b0856f76b96c882e8c365d9097faaa7ea4c76a73268512d2d6cf1.

## Lean result

The acquisition shift in Round 9 holds. For unrestricted tests, compare identification of the damaged masks alone with identifying the mask including absence and collecting all live labels. **One extra request always suffices on a family of at least two masks. It is necessary when the sets of surviving keys are pairwise incomparable.** This includes the released antichain claim with distinct keys. Incomparability of path masks alone fails for shared keys.

In Receipts.Policy, Solve takes a call count, a family of possible loss masks and a set A of already read paths. A successful query reads its entire set and a failed query adds nothing. Identify omits the read obligation. Both branch on success or erasure only. equivalence proves exact feasibility starting empty against the earlier Tree model where subsequent requests can depend on all named returned Boolean values. Necessity fixes all labels to zero. Sufficiency compiles status decisions that work for every assignment. Pads can be empty. The model assumes arbitrary independent static labels per known key and one stable loss mask.

FinalCall.last gives a complete one-call criterion for arbitrary A. Zero or one candidate mask is easy. Otherwise exactly two must remain, orientable as f to succeed and g to erase. Some path must be live in f and dead in g. Every key still live in g must already be represented in A. Asking for all live paths of f suffices. With distinct keys and a feasible prior transcript, A is safe in both worlds, forcing f to be a proper subset of g. Nesting alone leaves a possible outstanding obligation. The auxiliary theorem with arbitrary A permits previous knowledge outside the current safe region.

Shift.upper lifts an identification policy. At a success branch isolating f, widen its incoming test to all paths live in f. The old successes must remain clear after widening. This is guaranteed at an isolated branch and failed tests stay failed. Use the final call to separate absence. Other branches can acquire what remains in the identified world. A draft attempted to infer preserved success solely from set inclusion. Its failure exposed the missing condition, now explicit. truncate drops the final call under Gap and SafeSeen. The last criterion would otherwise require a key live in the erasure world and gone in the successful world to have been read already. The exact shift theorem restricts to damaged worlds first. distinctKeys identifies Gap for the identity key with the antichain condition. Gap is sufficient and is not asserted necessary for a particular optimum.

PairedGap.splitCosts uses the same singleton masks on the 2^b−2 nonconstant Boolean words of length b≥3. Identification alone needs b calls. Acquiring with a shared key per complementary pair also needs b, via the earlier fixed code. Independent keys need b+1. Each case proves feasibility and failure one level below. Shorter trees pad, and leaves bounds identification directly. This is an infinite separation on identical outage geometry.

[D’yachkov et al.](https://arxiv.org/abs/1607.00507) study adaptive identification with edge-detecting tests. Complementing a requested set converts anonymous success into containment of the unknown footprint in the complement. Our additional obligations include arbitrary readable labels under absence and known key copies. No priority claim.

## Tests and limits

A fresh Sol confirmed the final erasure obstruction and found the two-path exception with all three nonempty masks. Two singleton calls recover everything including absence, already the identification depth for three damaged states. Another Sol checked SafeSeen, the initial state and minimum-depth quantification. Inference costs unknown. Draft compilation required the inherited History import and changes to list simplification.

shift.py enumerated all families of at least two nonempty masks on two and three paths, and sizes two through four on four paths. Among 2,049 families, 156 antichains obeyed the independent shift and 208 other families saved the extra call. It checks singleton-family limits, the one-call criterion throughout recursion and seven outcomes of the paired code. The saved native.py fixture was rerun on six paths with 21 batched calls and 42 singleton controls. Missing names were suppressed in the decoder, and all matched. Real diagnostics can name a missing path. No injection of transient faults, native query lower bound or implementation of the general outage model is claimed.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3110 from 81d28f48bb2ed7117d68f06f55a34baddf33cda8cb36b70fbe383fcda0fc1024 to ad744f20343c395d7273e9a6adecd59abeb386422ed2698870924f652b89909e. Verified bytes, mode and revision on all 73 paths. CLI/MCP clean 2bb27f6. Python 3.13. Scoped cargo fmt only with inherited host lock advisory and no Rust tests. Lean 4.37.1 fresh build of 49 modules and 322 named theorems. Forty axiom-free. Overlapping uses of propext 282, Classical.choice 243 and Quot.sound 261.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 9
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 5
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-shift/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/shift.py
    python3.13 -B research/lean/native.py
    CHECK_CHANGED_FILES="$(vepo ls ad744f20343c395d7273e9a6adecd59abeb386422ed2698870924f652b89909e research/lean)" vepo check

Next. Can the mixed-group identification construction attain U without an added level?
