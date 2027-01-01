"""Check the surcharge through both changes of regime."""
from itertools import combinations
from forkreturn_cut_control import execute,parse


def run(where,build=False):
    src="#eval do\n"
    expected=[]
    for t in range(5,10):
        cases=[list(xs)+[i] for xs in combinations(range(1,t),3) for i in range(1,t) if i not in xs]
        src+=f"""  for p in ({cases} : List Word) do
    let xs := (p : Word).take 3
    let i := p[3]!
    for h in [2,3,4,5,6,30] do
      let c := ForkSlots.capacity xs h {t}
      let w := (ForkReturn.plan xs {t} i (c+1)).inputs
      let v := (ForkSkew.packet xs {t} i h).inputs
      IO.println (w.length,v.length,w.eraseDups.length,ForkReturn.surcharge xs i c)
"""
        for a,b,c,i in cases:
            for h in [2,3,4,5,6,30]:
                k=min(t-3,h)
                m=sum(x>i for x in [a,b,c])
                p=max(6,3*(k-2)+m)
                cost=0 if k<3 else m if k==3 else 3
                expected.append((p+cost,(p,(6,cost))))
    assert list(map(parse,execute(where,src)))==expected
    print(len(expected),"length and surcharge checks")
