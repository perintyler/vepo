"""Every pair of single erased attempts, including simultaneous loss."""
from ast import literal_eval
from historylosses_controls import execute

pre="""def play (f g : Nat → Bool) (u v : List Nat) (i : Nat) : Dual → Nat × List Nat
  | .stop b => (b.toNat,[])
  | .ask L step =>
    let p := if i∈u then none else some (f L)
    let q := if i∈v then none else some (g L)
    let r := play f g u v (i+1) (step (p,q))
    (r.1,L::r.2)
"""


def run(where,build=False):
    src=pre+"""#eval do
  for c in [2,3,4] do
    let k := HistoryPairRetry.attempts c 2
    for i in List.range' 2 (2*c-1) do
      for j in List.range' 2 (2*c-1) do
        for u in List.range (k+1) do
          for v in List.range (k+1) do
            IO.println (play (bit i) (bit j) [u] [v] 0 (HistoryLosses.strategy c k 0 1 2))"""
    lines=execute(where,src)
    it=iter(lines)
    for c in [2,3,4]:
        k=(2*c-2).bit_length()+2
        worst=0
        for i in range(2,2*c+1):
            for j in range(2,2*c+1):
                for u in range(k+1):
                    for v in range(k+1):
                        ans,qs=literal_eval(next(it))
                        assert ans==int(i==j) and all(1<=q<=2*c+1 for q in qs)
                        assert all(q>=len(qs) or qs[q]==qs[q+1] for q in [u,v])
                        worst=max(worst,len(qs))
        assert worst==k
    assert not list(it)
    print(len(lines),"tree paths including simultaneous and staggered erasures")
