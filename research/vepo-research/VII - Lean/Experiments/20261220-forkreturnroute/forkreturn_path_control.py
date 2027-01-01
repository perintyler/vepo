"""Check the exact first crossing under every permutation of four internal ranks."""
from itertools import permutations
from forkreturn_cut_control import execute,parse,loop
from forkexit_family_control import distances


def run(where,build=False):
    xs=[2,4,6]
    i=3
    src="""#eval do
"""
    cases=[]
    for order in permutations([0,1,5,7]):
        for y in xs:
            hs=list(order)
            src+=f"  IO.println (ForkReturn.loop {xs} {hs} 8 {i} {y})\n"
            cases.append((hs,y))
    for (hs,y),line in zip(cases,execute(where,src),strict=True):
        g=parse(line)
        assert g==loop(xs,i,hs,y)
        for x in xs:
            d=distances(g,x)
            assert d[i]==1 and d[y]==(0 if x==y else 6)
            assert set(d)&set(xs)=={x,y}
            assert all(d[a]==j+2 for j,a in enumerate(hs))
        assert distances(g,i)[y]==5
    print(len(cases),"cyclic paths and 216 origin rows")
