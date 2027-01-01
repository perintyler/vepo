"""Show why neither field of the joint observation can be discarded."""
from itertools import permutations
from forkdual_root_control import execute,pre,call,check


def run(where,build=False):
    i=1
    g=[(x,i) for x in [2,3,4]]
    cases=[(list(ids),es,6,i,3) for ids in permutations([2,3,4])
           for es in (g,g[1:],g+[(3,0),(4,0)])]
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*p) for p in cases)))
    for j in range(0,len(cases),3):
        a,b,c=[check(lines,*p) for p in cases[j:j+3]]
        assert a[0]==c[0] and a[1]==b[1]
        assert a[2] and not b[2] and not c[2]
    assert not list(lines)
    print("18 graphs and permutations, one deletion isolated by raw and one rival by maxima")
