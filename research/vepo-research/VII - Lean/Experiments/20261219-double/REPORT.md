# Exact price of observing both words

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

DoubleQuery.optimum and withoutAdvice establish a worst-case deterministic budget of ceiling(m/2) joint ID observations for every m>0 on the depth-three QueryDAG family. As before, a query specifies an independent legal finite fresh extension of the fixed old graph. DoubleQuery.Allowed reserves the old block below 4*N for old IDs. A word can use any visible input or appended vertex. DoubleQuery.observe uses Envelope.maxima, keeping first occurrences of maximal inputs in order, and Picks, giving separately the winning ID on the full word and on that maximal list. Neither comparison reports scores. Each is empty when infeasible or shorter than two. Invalid requests give the fixed empty response. The output must give exactly the minimizing labels at zero among targets used at both zero and its twin. Duplicate output labels and their order do not matter. The bound holds both without advice and when the common book and entire extension optimum total relation are provided free.

## Proof and control

DoubleQuery.routes and commonMax show that the maximal list is independent of the variant. The planner can compute it using the known baseline. DoubleQuery.emulate therefore simulates each joint request by two scored single comparisons. The previous m-request lower bound applies on the baseline trace even if some simulated questions are wasted.

For private i<j append a child f with parents i,j. Compare [0,twin,f,j,0]. The last zero repeats the first and j is reached from f. The maximal list is [0,twin,f]. On the full word the only eligible private sink is j. It ties global A at ten unless changed, in which case it costs eleven. On the maximal word both private sinks are eligible. Sink i is first lexically and ties A at six unless changed, in which case it costs seven. DoubleQuery.answers proves the two independent tests. For a remaining unpaired index use [0,twin,1] after scanning from the high end. DoubleQuery.scanLaw and length give the complete scan and its exact budget.

Compare [Valiant on parallel comparisons](https://www.cs.cmu.edu/~guyb/paralg/papers/Valiant75.pdf). Simulating two comparisons sequentially is standard. Here both outputs arise from a single graph and word, with the second input forced by dominance. The matching construction proves simultaneous testing despite that restriction. A fresh Sol supplied a second construction using two more children to avoid repeating zero. That construction has not been formalized. A separate Sol checked the types and flagged the high fresh-ID condition, which narrows the prospective statement. More general separation is a separate obligation. Costs unknown.

double_control.py uses the independently derived graph rows and child update in pool_control.py, reads the actual Lean test words and checks the two lexical comparisons and duplicate/dominance controls. All 880 synthetic comparisons passed for m=1 through 10. A disposable native chain gave the expected singleton absence after maximal reduction. Only its parent relation and ID order come from Vepo. The synthetic graphs, append and exact oracle remain mathematical. The cost unit is one observation, with no bound on local computation.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3317 from b6e69a121540c6a1bd4272dcfb61dcab4b1d2eb0f5382fd2a5d1b7ecbe5b5e41 to 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8. Sync and all 600 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 503 modules, 2,526 theorems. Dependencies overlap, propext 2,389, Classical.choice 2,176, Quot.sound 2,269, 135 axiom-free. One guarded revision, shared clean replay and shared test logs for double and functions. The two Python controls ran with the same fresh temporary Lean objects, target_control.run first and double_control.run with build=False. Commands below permit separate clean reproduction.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-double/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/double_control.py
    CHECK_CHANGED_FILES="$(vepo ls 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8 research/lean)" vepo check

Next drop the fresh-ID cut and generalize to arbitrary outputs.
