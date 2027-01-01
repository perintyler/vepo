"""Check the chain that forces the raw-length increment."""
from itertools import permutations
from forktoll_maxima_control import chain,verify,observe,execute
from forkexit_family_control import parse


def run(where,build=False):
    ids=[2,3,4]
    src="#eval do\n"
    cases=[]
    for i in [1,5]:
        model=[(x,i) for x in ids]
        for k in range(1,5):
            for x,y in permutations(ids,2):
                g=model+chain(x,y,6,k)
                src+=f"  IO.println (ForkToll.cross {ids} {x} {y} 6 {i} {k})\n"
                cases.append(g)
                for m in (k+1,k+2):
                    w=[x]+[y]*(m-1)
                    assert observe(model,w)[1]==(m,i)
                    assert observe(g,w)[1]==min((m,i),(k+1,y))
    assert list(map(parse,execute(where,src)))==cases
    verify(where,[(cases[0],[2,3]),(cases[0],[2,3,3]),
                  (cases[24],[2,3]),(cases[24],[2,3,3])])
    print(len(cases),"chains at both endpoint orders, 96 tie or strict tests")
