# Exact length with mixed ranks

Keep the [2N distinct label limit](FORKWEIGHT.md). For one fixed question in Space with B≤T, put C=min(h,T−N) and let m count visible ports ranked after i. The minimum raw length for deciding the class or separating the model is

    2N                    if C ≤ N
    N(C−N+1) + m          if C > N.

`ForkSkew.price` proves both directions. `attain` uses Domain and B≤T. For C≤N use the earlier packet without repetition. Otherwise supply C−N copies of the middle list, all N upper inputs and an extra middle tip per later port. This preserves the ordered maxima. The extra tips let a later port beat i strictly where an earlier one wins by tying.

## Exact cutoff

With r+1 full middle copies plus the extra tips write K=N+r+1. Under bounded unit rows, Domain, i below T and a chain index list containing all ports, `law` proves the two picks select i exactly when all three conditions hold.

* Every port links directly to i and no earlier hidden label is a direct parent of two different ports.
* Every path between distinct ports is longer than K.
* K≤L+2, with L the length of the chain index list.

The fresh detour to an omitted port costs L+4. The long packet uses K=C and L=max(N,C−2). This threshold is sharp within the construction. The price counts positions and leaves optimization of extension size open.

## Executable

```lean
import SkewRun
open Envelope
#check ForkSkew.check
#eval (ForkSkew.packet [2,4,6] 9 3 6).inputs.length
#eval ForkSkew.run [2,4,6] 9 3 6 [(2,3),(4,3),(6,3)]
#eval ForkSkew.run [2,4,6] 9 3 6 [(2,3),(4,3),(6,3),(2,0),(0,1),(1,5),(5,7),(7,8),(8,6)]
```

Expect 14, true and false. `size` requires only distinct ports. `check` assumes Domain, B≤T, bounded exposure and Fits. It trims old edges but decides membership of the original graph. The bounded test alone admits a cycle where a crossing goes through i and costs C+1. The Vepo fixture supplies old parent edges and ranks. New tips and fault injections are simulated.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkSkew.check
python3.13 -B research/lean/forkskew_controls.py
```
