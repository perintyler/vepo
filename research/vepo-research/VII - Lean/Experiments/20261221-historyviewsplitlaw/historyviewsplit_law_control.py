"""Test every refinement on a three-element domain against the witness family."""
from historyviewsplit_path_control import product,execute,table


def run(where,build=False):
    keys=[[0,0,0],[0,0,1],[0,1,0],[0,1,1],[0,1,2]]
    rows=table(where,keys)
    code=f"""def keys3 : List (List Nat) := {keys}
#eval do
  for key in keys3 do
    for b in [:2] do
      for a in [:3] do
        for i in [:3] do
          for j in [:3] do
            let f := fun z : Nat => (key : List Nat)[z]?.getD 0
            let t := path Unit a i
            let u := path Unit a j
            let c : Cap Nat := ⟨1,b,fun k => if k==0 then 1 else 2⟩
            IO.println (ViewInterval.accepts [t] [u] f t c 1).toNat
"""
    src=list(map(int,execute(where,code)))
    assert len(src)==270
    checks=0
    for r,f in enumerate(keys):
        for s,g in enumerate(keys):
            if any(g[i]==g[j] and f[i]!=f[j] for i,j in product(range(3),repeat=2)):
                continue
            for b,mask in product(range(2),range(8)):
                ok=all(not src[54*r+27*b+h] or rows[s*27+h][2]
                       for h in range(27) if (mask>>(h//9))&1)
                active=any((mask>>a)&1 and b and f[a]==0 for a in range(3))
                assert ok==(not active or r==s)
                checks+=1
    print(checks,"refinement, budget and target combinations")
