"""Check exact length and one-occurrence losses for every destination."""
from itertools import combinations,permutations
from forkskew_inputs_control import execute,parse,observe
from forkslots_line_control import road

def packet(where,xs,i,c,method="ForkRepeat.boundedPacket"):
    t=c+len(xs)
    src=f"""#eval do
  let p := {method} {xs} {t} {i} {c}
  IO.println p.rows
  IO.println p.inputs
  IO.println (ForkWeight.minimumLength {xs} {i} {c})
"""
    rows,w,n=map(parse,execute(where,src))
    assert n==max(2*len(xs),len(xs)*(c-len(xs)+1)+sum(i<x for x in xs))
    return [(x,y) for x,ps in rows for y in ps],w,n


def run(where,build=False):
    src="#eval do\n"
    expected=[]
    for t in range(5,10):
        cases=[list(xs)+[i] for xs in combinations(range(1,t),3) for i in range(1,t) if i not in xs]
        src+=f"""  for p in ({cases} : List Word) do
    let xs := (p : Word).take 3
    let i := p[3]!
    for h in [2,3,4,5,6,30] do
      let w := (ForkSkew.packet xs {t} i h).inputs
      IO.println (w.length,w.eraseDups.length)
"""
        for a,b,c,i in cases:
            for h in [2,3,4,5,6,30]:
                expected.append((max(6,3*(min(t-3,h)-2)+sum(x>i for x in [a,b,c])),6))
    assert list(map(parse,execute(where,src)))==expected
    ids=[2,4,6]
    count=0
    for i in [1,3,5,7]:
        ext,w,n=packet(where,ids,i,5,"ForkSkew.packet")
        free=[x for x in range(8) if x not in ids+[i]]
        assert len(w)==n
        for x,y in permutations(ids,2):
            g=ext+road(ids,free,x,y,i)
            assert observe(g,w)[1][1]==y
            j=ids.index(y)
            shorter=w[:j]+w[j+1:]
            assert set(shorter)==set(w)
            _,a,b=observe(g,shorter)
            assert a[1]==b[1]==i
            count+=1
    print(len(expected),"length pairs and",count,"one-occurrence failures")
