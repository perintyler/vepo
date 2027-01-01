# Fixed lists under the same loss contract

LossFixed.separate requires e+1 differences from the matching transcript on every wrong graph. Otherwise erase just those differences to obtain identical tapes. LossCharge.fixedLower uses disjoint obligations to add the requirements, even for arbitrary word lengths and an arbitrary deterministic decoder. Repeating each word e+1 times suffices. LossCompare.comparison proves both optima. Fixed positions count against the full list budget.

On two ports at h=2, e=2, a matching graph, an empty graph and two directional additions were tested on all masks of length six with up to two losses. All 88 tapes worked. Erasing all three copies of the decisive word on a wrong graph produced a false positive outside the contract.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Model and prior art

Round 2 Algebra compares visible scores and winners, including absence. Unit directed edges, zero self, least ID on score ties, repeated ports. Take N≥2 distinct ports below B and one invisible i<B. The model points each port to i. Every candidate is a finite DAG with h≥1 hidden slots including i. The observer returns an ID and total on valid words with at least two visible occurrences. Other words give no information. A delivered absence is distinct from a lost attempt. No wrong delivered answers. A single allowance e counts erased attempts.

Foundations motivates comparing adaptive and fixed tests. Possibility's output is one membership bit for a specified class. Computation counts attempts. C is N choose two for one slot, N(N−1) minus b choose two for two slots with b ports below i, and N(N−1) for three or more slots. See FORKLIMIT.md and FORKLOSS.md. [Goldman §5.1](https://people.csail.mit.edu/rivest/student-theses/phd-1990-goldman.pdf#page=89) defines teaching sequences. [Angluin §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) studies exact identification through queries. The lower bound here uses a distinct scored path example per required multiset and separates the effect of marked losses for two access models.

A fresh Sol independently identified private paths, disjoint obligations and the first-e erasure adversary. Only the scored case is claimed. A separate Sol type audit confirmed both optima for Small, including the distinction between erasure and null reply. Both assignments at M378, cost unknown. The guarded name check preserved LossCapacity and selected LossCharge for the new proof. No native erasure API or runtime claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3676 from 2184b244c3d52226d8c028273bb30123267e190f18376231de720c292703a40d to 7b39347b764e6e1023e0bf0262034fad37ab56a3edf88869aa650efefce86f14. Sync and all 2157 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkloss_controls.py fresh snapshot rebuilt the LossCompare closure, 488 modules and 2200 named theorems under warnings as errors. Axiom counts overlap, with propext 2090, Classical.choice 1922, Quot.sound 2007 and 110 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkfixedloss/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkLoss.comparison
    python3.13 -B research/lean/forkloss_controls.py forkloss_fixed_control
    CHECK_CHANGED_FILES="$(vepo ls 7b39347b764e6e1023e0bf0262034fad37ab56a3edf88869aa650efefce86f14 research/lean)" vepo check

    python3.13 -B research/lean/forkloss_controls.py

Next compare traces over acquired rows.
